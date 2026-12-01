"""Mauritania localization pack (added by the COMPURIM fork).

Hotel stays and hotel F&B are standard-rated TVA supplies at 16% (Code
général des impôts). Prices are in ouguiya (MRU). The tax ID printed on
invoices is the NIF. No government e-filing hook: the TVA return is filed
on the DGI's télédéclaration site from the accounting system (Odoo), which
receives every closed Kamra invoice.

Copied to kamra/localization/mauritania.py and registered under
"Mauritania" in hooks.kamra_localization by kamra/fork/make_fork.sh.
"""

from decimal import Decimal

import frappe

DEFAULT_VAT = Decimal("16")

INVOICE_TITLE = "Facture"
DEFAULT_CURRENCY = "MRU"
# foreign money guests bring most; Settings, Finance, Exchange rates can change it
FX_CURRENCIES = ["EUR", "USD", "XOF", "MAD", "DZD", "SAR", "AED", "CNY"]
DEFAULT_TIMEZONE = "Africa/Nouakchott"
DEFAULT_NATIONALITY = "Mauritanienne"
# a passport or ID card MRZ names the country by this code
HOME_COUNTRY_ISO3 = "MRT"
PRIVACY_AUTHORITY = "l'Autorité de protection des données à caractère personnel (APD)"
ID_TYPES = ["Carte d'identité nationale", "Passport", "Carte de séjour", "Driving License", "Other"]
# Bankily, Masrvi, Sedad... are recorded as Bank Transfer with the wallet in the reference
PAYMENT_MODES = ["Cash", "Card", "Bank Transfer"]
# MRU notes and coins the till counts at close, largest first
CASH_DENOMINATIONS = (1000, 500, 200, 100, 50, 20, 10, 5, 1)


def calculate_room_tax(property, room_type_doc, nightly_rate) -> Decimal:
	"""Flat TVA - the room type's tax percent, unset means 16%."""
	v = room_type_doc.get("tax_percent") if room_type_doc else None
	return Decimal(str(v)) if v else DEFAULT_VAT


def fnb_tax_rate(property) -> float:
	"""Restaurant and bar sales carry the same standard TVA."""
	rates = frappe.get_all(
		"Room Type", filters={"property": property, "disabled": 0},
		pluck="tax_percent", limit=5)
	first = next((r for r in rates if r), None)
	return float(first) if first else float(DEFAULT_VAT)


def tax_rate_options(property) -> list:
	# 0 for exempt lines (deposits, disbursements), 16 standard
	return [0, 16]


def invoice_context(prop_doc) -> dict:
	return {
		"tax_label": "TVA",
		"tax_id_label": "NIF",
		"service_code": None,
		"sac": None,
		"place_of_supply": prop_doc.get("city") or prop_doc.get("state"),
		"split": [("tva", Decimal("1"))],
		"footer": "Facture établie par informatique.",
	}


def locale(prop_doc) -> dict:
	return {
		# trailing space: "MRU 1 500" - the UI concatenates symbol+amount
		"currency_symbol": "MRU ",
		"locale": "fr-FR",
		"currency": prop_doc.get("currency") or "MRU",
		"tax_label": "TVA",
		"tax_id_label": "NIF",
		"tax_rates": tax_rate_options(prop_doc.name),
	}
