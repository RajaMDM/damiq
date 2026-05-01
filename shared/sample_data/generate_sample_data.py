"""
Generate deliberately dirty sample data for FORGE.

This script writes per-domain CSV files into shared/sample_data/. Each domain
has data from 2-3 fictitious source systems with overlapping records, typos,
casing variance, format mismatches, and missing fields — i.e. real enterprise
mess.

Brands used (all fictitious):
    Lumora Retail, Cresta Markets         — customers
    Vendara, Northpine Goods              — products
    Tessellate Logistics, Marigold Supply — vendors
    Helix Foundry, Brightline Energy,
        Stratamatter Corp                  — asset operators
    Lumora Retail, Cresta Markets         — locations (store networks)
    Quanton Industrial                    — employees / HRIS
    Aldermere Capital, Verity Banking     — counterparties

Run:
    python shared/sample_data/generate_sample_data.py

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import csv
import random
from pathlib import Path

random.seed(42)  # reproducible dirt

OUTDIR = Path(__file__).parent


# ---------------------------------------------------------------------------
# CUSTOMER — sources: Lumora Retail loyalty + Cresta Markets e-commerce
# ---------------------------------------------------------------------------


def gen_customers() -> None:
    lumora = [
        # Lumora uses underscored snake_case columns
        {"cust_id": "LUM-1001", "first_nm": "Aria", "last_nm": "Quinn", "email_addr": "aria.quinn@example.com",
         "mobile": "+1-415-555-0188", "dob": "1989-04-12", "addr_line": "47 Linden Ave", "city": "Oakland",
         "state": "CA", "postal": "94612", "country": "USA", "loyalty_no": "LUMA-99014"},
        {"cust_id": "LUM-1002", "first_nm": "Marcus", "last_nm": "Bellweather", "email_addr": "m.bellweather@example.com",
         "mobile": "415.555.0142", "dob": "1976-11-03", "addr_line": "12 Mariposa St", "city": "San Francisco",
         "state": "CA", "postal": "94107", "country": "USA", "loyalty_no": "LUMA-99021"},
        {"cust_id": "LUM-1003", "first_nm": "Priya", "last_nm": "Vance", "email_addr": "priya.vance@example.com",
         "mobile": "+44 20 7946 0958", "dob": "1992-07-22", "addr_line": "8 Carlisle Mews", "city": "London",
         "state": "", "postal": "NW1 5LX", "country": "United Kingdom", "loyalty_no": "LUMA-99033"},
        {"cust_id": "LUM-1004", "first_nm": "Theo", "last_nm": "Okafor", "email_addr": "theo.okafor@example.com",
         "mobile": "+971-50-555-0117", "dob": "1985-02-18", "addr_line": "Villa 22, Al Wasl Rd", "city": "Dubai",
         "state": "", "postal": "00000", "country": "UAE", "loyalty_no": "LUMA-99045"},
        {"cust_id": "LUM-1005", "first_nm": "Sofia", "last_nm": "Larkspur", "email_addr": "sofia.l@example.com",
         "mobile": "+1-212-555-0199", "dob": "1994-09-30", "addr_line": "210 W 21st St Apt 4B", "city": "New York",
         "state": "NY", "postal": "10011", "country": "USA", "loyalty_no": "LUMA-99057"},
    ]

    # Cresta uses different headers, often more columns + different formatting
    cresta = [
        # Same person as LUM-1001 but slightly different (typo, capitalization, format)
        {"customer_number": "CR-7782", "full_name": "Aria Quin", "primary_email": "ARIA.QUINN@EXAMPLE.COM",
         "phone_number": "(415) 555-0188", "birth_date": "04/12/1989", "street": "47 linden avenue",
         "city": "Oakland", "region": "California", "zip_code": "94612-0001", "country_code": "US",
         "loyalty_membership": "", "marketing_consent": "Y"},
        # Same person as LUM-1002 — typo in last name
        {"customer_number": "CR-7783", "full_name": "Marcus Bellwether", "primary_email": "marcus.b@example.com",
         "phone_number": "+14155550142", "birth_date": "1976-11-03", "street": "12 Mariposa Street",
         "city": "San Francisco", "region": "CA", "zip_code": "94107", "country_code": "US",
         "loyalty_membership": "", "marketing_consent": "N"},
        # Genuinely new customer
        {"customer_number": "CR-7784", "full_name": "Hannelore Brooks", "primary_email": "h.brooks@example.com",
         "phone_number": "+1 (646) 555-0167", "birth_date": "1981-06-15", "street": "1300 Avenue of the Americas",
         "city": "New York", "region": "NY", "zip_code": "10019", "country_code": "US",
         "loyalty_membership": "CR-LOYAL-44781", "marketing_consent": "Y"},
        # Same person as LUM-1003 but different format
        {"customer_number": "CR-7785", "full_name": "Priya Vance", "primary_email": "priya.vance@example.com",
         "phone_number": "020 7946 0958", "birth_date": "1992-07-22", "street": "8 Carlisle Mews",
         "city": "London", "region": "Greater London", "zip_code": "NW1 5LX", "country_code": "GB",
         "loyalty_membership": "", "marketing_consent": "Y"},
        # Brand new customer (business)
        {"customer_number": "CR-7786", "full_name": "Wattlebrook Holdings Ltd", "primary_email": "ar@wattlebrook.example",
         "phone_number": "+44 20 7946 0123", "birth_date": "", "street": "120 Cheapside",
         "city": "London", "region": "", "zip_code": "EC2V 6DN", "country_code": "GB",
         "loyalty_membership": "", "marketing_consent": "N"},
    ]

    _write_csv(OUTDIR / "customer__lumora_retail.csv", lumora)
    _write_csv(OUTDIR / "customer__cresta_markets.csv", cresta)


# ---------------------------------------------------------------------------
# PRODUCT — sources: Vendara PIM + Northpine Goods catalog
# ---------------------------------------------------------------------------


def gen_products() -> None:
    vendara = [
        {"product_code": "VND-22041", "title": "Aerie 250ml Stainless Bottle - Slate",
         "brand_name": "Aerie", "category_path": "Drinkware/Bottles/Stainless",
         "price_usd": "18.50", "uom": "ea", "status": "ACTIVE",
         "color": "Slate", "capacity_ml": "250"},
        {"product_code": "VND-22042", "title": "Aerie 500ml Bottle - Slate",
         "brand_name": "Aerie", "category_path": "Drinkware/Bottles/Stainless",
         "price_usd": "22.00", "uom": "ea", "status": "ACTIVE",
         "color": "Slate", "capacity_ml": "500"},
        {"product_code": "VND-31055", "title": "Cinder Pro Coffee Grinder",
         "brand_name": "Cinder", "category_path": "Kitchen/Small Appliances",
         "price_usd": "189.00", "uom": "ea", "status": "ACTIVE",
         "color": "Black", "capacity_ml": ""},
        {"product_code": "VND-31056", "title": "Cinder Manual Grinder",
         "brand_name": "Cinder", "category_path": "Kitchen/Small Appliances",
         "price_usd": "65.00", "uom": "ea", "status": "DISCONTINUED",
         "color": "Black", "capacity_ml": ""},
        {"product_code": "VND-44071", "title": "Brackenwood 100% Cotton Tee - Heather Grey - M",
         "brand_name": "Brackenwood", "category_path": "Apparel/Mens/Tees",
         "price_usd": "29.95", "uom": "ea", "status": "ACTIVE",
         "color": "Heather Grey", "capacity_ml": ""},
    ]

    northpine = [
        # Same product as VND-22041 — different SKU format, different name
        {"sku": "NP_BOT_250_SLATE", "name": "Aerie Stainless Steel Water Bottle 250 ml (Slate)",
         "manufacturer": "AERIE", "cat": "Drinkware > Bottles",
         "list_price": "$18.50", "unit": "EACH", "lifecycle": "Active",
         "attr_color": "slate", "attr_size_ml": "250"},
        # Same as VND-22042
        {"sku": "NP_BOT_500_SLATE", "name": "Aerie 500ml Bottle Slate Color",
         "manufacturer": "Aerie", "cat": "Drinkware > Bottles",
         "list_price": "22.00", "unit": "EACH", "lifecycle": "Active",
         "attr_color": "slate", "attr_size_ml": "500"},
        # Same as VND-31055 — different name, missing description
        {"sku": "NP_GR_PRO_BLK", "name": "Pro Burr Grinder by Cinder",
         "manufacturer": "Cinder Co.", "cat": "Kitchen Appliances",
         "list_price": "189", "unit": "EACH", "lifecycle": "Active",
         "attr_color": "Black", "attr_size_ml": ""},
        # Brand new product
        {"sku": "NP_KETT_ELECTRIC", "name": "Cinder Electric Pour-Over Kettle 1L",
         "manufacturer": "Cinder", "cat": "Kitchen Appliances",
         "list_price": "129.00", "unit": "EACH", "lifecycle": "New",
         "attr_color": "Stainless", "attr_size_ml": "1000"},
        # Brand new product
        {"sku": "NP_TEE_BLACK_L", "name": "Brackenwood Cotton Tee — Onyx Black, Large",
         "manufacturer": "Brackenwood", "cat": "Apparel > Tees",
         "list_price": "29.95", "unit": "EACH", "lifecycle": "Active",
         "attr_color": "Onyx Black", "attr_size_ml": ""},
    ]

    _write_csv(OUTDIR / "product__vendara.csv", vendara)
    _write_csv(OUTDIR / "product__northpine.csv", northpine)


# ---------------------------------------------------------------------------
# VENDOR — sources: Tessellate Logistics SAP + Marigold Supply Coupa
# ---------------------------------------------------------------------------


def gen_vendors() -> None:
    tessellate = [
        {"vend_id": "TES-V-30021", "vendor_name": "Northwind Components GmbH",
         "tax_id": "DE123456789", "duns": "12-345-6789",
         "address1": "Industriestraße 14", "city": "Munich", "state": "BY",
         "postal": "80339", "country": "DE",
         "contact_email": "ar@northwind-components.example",
         "phone": "+49 89 1234 5678", "tier": "STRATEGIC"},
        {"vend_id": "TES-V-30022", "vendor_name": "Pinemark Logistics Ltd",
         "tax_id": "GB987654321", "duns": "98-765-4321",
         "address1": "Unit 7 Pinegrove Estate", "city": "Manchester", "state": "",
         "postal": "M15 4FN", "country": "GB",
         "contact_email": "billing@pinemark.example",
         "phone": "+44 161 555 0011", "tier": "PREFERRED"},
        {"vend_id": "TES-V-30023", "vendor_name": "Cobalt Industrial Solutions",
         "tax_id": "US-EIN-994455667", "duns": "44-556-6770",
         "address1": "1700 Industrial Pkwy", "city": "Houston", "state": "TX",
         "postal": "77032", "country": "US",
         "contact_email": "ap@cobaltind.example",
         "phone": "+1-713-555-0142", "tier": "APPROVED"},
    ]

    marigold = [
        # Same as Northwind Components but with different formatting
        {"supplier_code": "MG-S-7821", "legal_name": "Northwind Components G.m.b.H.",
         "vat_number": "DE123456789", "duns_number": "123456789",
         "street": "Industriestrasse 14", "city": "München",
         "region": "Bayern", "zip": "80339", "iso_country": "DEU",
         "ar_email": "AR@northwind-components.example",
         "phone_e164": "+498912345678", "category": "Strategic"},
        # Brand new
        {"supplier_code": "MG-S-7822", "legal_name": "Stratamatter Corp",
         "vat_number": "US-EIN-553311009", "duns_number": "55-331-1009",
         "street": "240 Foundry Way", "city": "Pittsburgh",
         "region": "PA", "zip": "15201", "iso_country": "USA",
         "ar_email": "ap@stratamatter.example",
         "phone_e164": "+14125550199", "category": "Preferred"},
        # Same as Cobalt Industrial Solutions but missing fields
        {"supplier_code": "MG-S-7823", "legal_name": "Cobalt Industrial Solutions Inc",
         "vat_number": "", "duns_number": "445566770",
         "street": "1700 Industrial Parkway", "city": "Houston",
         "region": "Texas", "zip": "77032", "iso_country": "USA",
         "ar_email": "ap@cobaltind.example", "phone_e164": "+1-713-555-0142",
         "category": "Approved"},
    ]

    _write_csv(OUTDIR / "vendor__tessellate.csv", tessellate)
    _write_csv(OUTDIR / "vendor__marigold.csv", marigold)


# ---------------------------------------------------------------------------
# ASSET — sources: Helix Foundry CMMS + Brightline Energy SCADA + Stratamatter ERP
# ---------------------------------------------------------------------------


def gen_assets() -> None:
    helix_cmms = [
        # Helix uses CMMS conventions (asset_no, location_code)
        {"asset_no": "HF-PMP-00412", "serial_num": "SN-BLR-2021-9912",
         "asset_name": "Centrifugal Pump Unit 12", "asset_class": "INDUSTRIAL",
         "asset_subtype": "centrifugal pump", "manufacturer": "GraingerWorks",
         "model_no": "GW-CP-450",
         "site_code": "HF-PLT-NORTH", "criticality": "high",
         "lifecycle": "Operational", "install_dt": "2021-04-15",
         "purchase_cost": "47500.00", "currency": "USD"},
        {"asset_no": "HF-MTR-00514", "serial_num": "SN-MTR-09812",
         "asset_name": "Conveyor Motor #14", "asset_class": "INDUSTRIAL",
         "asset_subtype": "induction motor", "manufacturer": "VoltCraft",
         "model_no": "VC-IM-37",
         "site_code": "HF-PLT-NORTH", "criticality": "medium",
         "lifecycle": "Operational", "install_dt": "2019-08-22",
         "purchase_cost": "8200.00", "currency": "USD"},
        {"asset_no": "HF-HVAC-001", "serial_num": "HVAC-9921",
         "asset_name": "Roof HVAC Unit Plant North", "asset_class": "FACILITY",
         "asset_subtype": "rooftop unit", "manufacturer": "ClimaCore",
         "model_no": "CC-RTU-25",
         "site_code": "HF-PLT-NORTH", "criticality": "medium",
         "lifecycle": "Under_Maintenance", "install_dt": "2017-06-01",
         "purchase_cost": "32100.00", "currency": "USD"},
        {"asset_no": "HF-LAP-1102", "serial_num": "LT-X1-77293",
         "asset_name": "ThinkPad X1 - Engineering Pool 02", "asset_class": "IT",
         "asset_subtype": "laptop", "manufacturer": "Lenovo",
         "model_no": "X1 Carbon Gen 11",
         "site_code": "HF-OFF-MAIN", "criticality": "low",
         "lifecycle": "Operational", "install_dt": "2024-02-10",
         "purchase_cost": "2450.00", "currency": "USD"},
        {"asset_no": "HF-SVR-3301", "serial_num": "SN-DELL-PE740-22",
         "asset_name": "PowerEdge R740 - Rack 3 - Slot 1", "asset_class": "IT",
         "asset_subtype": "server", "manufacturer": "Dell",
         "model_no": "PowerEdge R740",
         "site_code": "HF-DC-SOUTH", "criticality": "high",
         "lifecycle": "Operational", "install_dt": "2020-11-01",
         "purchase_cost": "9800.00", "currency": "USD"},
    ]

    # Brightline Energy SCADA — same physical pumps as Helix's, different ID system
    brightline_scada = [
        # Same as HF-PMP-00412 (different naming + serial format)
        {"tag_id": "BL.PUMP.NORTH.012", "device_serial": "BLR-2021-9912",
         "description": "Pump 12 - Process Water - Plant North", "category": "industrial",
         "type": "pump (centrifugal)", "make": "Grainger Works",
         "model": "GW-CP-450", "facility": "Plant North",
         "criticality_tier": "1", "state": "running",
         "commissioned": "15-Apr-2021", "capex_value": "47,500", "ccy": "USD"},
        # Same as HF-MTR-00514
        {"tag_id": "BL.MTR.NORTH.014", "device_serial": "MTR-09812",
         "description": "Motor 14 (Conveyor)", "category": "industrial",
         "type": "motor", "make": "VoltCraft", "model": "VC-IM-37",
         "facility": "Plant North", "criticality_tier": "2",
         "state": "running", "commissioned": "22 Aug 2019",
         "capex_value": "8200", "ccy": "USD"},
        # New — only Brightline has it (instrumentation)
        {"tag_id": "BL.SENS.SOUTH.044", "device_serial": "FT-44-22191",
         "description": "Flow Transmitter SOUTH-044", "category": "instrument",
         "type": "flow transmitter", "make": "MeasurePro",
         "model": "MP-FT-200", "facility": "Plant South",
         "criticality_tier": "2", "state": "running",
         "commissioned": "2022-09-30", "capex_value": "2150",
         "ccy": "USD"},
    ]

    # Stratamatter ERP — vehicle fleet only
    stratamatter_erp = [
        {"erp_asset_id": "SM-A-908211", "vin_or_serial": "1FTFW1ET5MFA12345",
         "asset_description": "Ford F-150 - Service Truck #11", "class_code": "FLEET",
         "sub_type": "pickup truck", "oem": "Ford", "model_year": "2021 F-150",
         "loc_id": "HF-OFF-MAIN", "biz_criticality": "low",
         "current_state": "OPERATIONAL", "in_service_date": "2021-07-12",
         "acq_cost": "45200.00", "currency_iso": "USD"},
        {"erp_asset_id": "SM-A-908212", "vin_or_serial": "VF1RFD00567890123",
         "asset_description": "Renault Master Van - Logistics", "class_code": "FLEET",
         "sub_type": "cargo van", "oem": "Renault", "model_year": "2022 Master",
         "loc_id": "HF-DC-SOUTH", "biz_criticality": "medium",
         "current_state": "OPERATIONAL", "in_service_date": "2022-03-01",
         "acq_cost": "38500.00", "currency_iso": "EUR"},
    ]

    _write_csv(OUTDIR / "asset__helix_cmms.csv", helix_cmms)
    _write_csv(OUTDIR / "asset__brightline_scada.csv", brightline_scada)
    _write_csv(OUTDIR / "asset__stratamatter_erp.csv", stratamatter_erp)


# ---------------------------------------------------------------------------
# LOCATION — sources: Lumora Retail store directory + Cresta Markets ops
# ---------------------------------------------------------------------------


def gen_locations() -> None:
    lumora_locations = [
        {"site_code": "LUM-STR-101", "site_name": "Lumora SF Mission",
         "type": "STORE", "parent": "LUM-REG-WEST",
         "addr": "2390 Mission St", "city": "San Francisco",
         "region": "CA", "zip": "94110", "country": "US",
         "lat": "37.7593", "lon": "-122.4187", "tz": "America/Los_Angeles",
         "since": "2018-09-15"},
        {"site_code": "LUM-STR-102", "site_name": "Lumora Oakland Broadway",
         "type": "STORE", "parent": "LUM-REG-WEST",
         "addr": "1850 Broadway", "city": "Oakland",
         "region": "CA", "zip": "94612", "country": "US",
         "lat": "37.8044", "lon": "-122.2712", "tz": "America/Los_Angeles",
         "since": "2019-04-22"},
        {"site_code": "LUM-DC-301", "site_name": "Lumora West DC",
         "type": "DISTRIBUTION_CENTER", "parent": "LUM-REG-WEST",
         "addr": "8200 W Cargo Way", "city": "Stockton",
         "region": "CA", "zip": "95206", "country": "US",
         "lat": "37.9577", "lon": "-121.2908", "tz": "America/Los_Angeles",
         "since": "2017-01-10"},
        {"site_code": "LUM-STR-201", "site_name": "Lumora London Spitalfields",
         "type": "STORE", "parent": "LUM-REG-EMEA",
         "addr": "108 Commercial St", "city": "London",
         "region": "Greater London", "zip": "E1 6LZ", "country": "GB",
         "lat": "51.5181", "lon": "-0.0750", "tz": "Europe/London",
         "since": "2020-11-18"},
    ]

    cresta_locations = [
        # Same as LUM-STR-101 but different format / name
        {"location_id": "CR-LOC-887", "location_label": "Mission Street SF Store",
         "loc_type": "Retail Store", "parent_id": "CR-REG-CALIF",
         "street_address": "2390 Mission Street", "city_name": "San Francisco",
         "state_province": "California", "postal": "94110-3215", "iso2": "US",
         "latitude": "37.7593", "longitude": "-122.4187",
         "timezone_iana": "America/Los_Angeles", "opened_on": "09/15/2018"},
        # Same as LUM-DC-301
        {"location_id": "CR-LOC-902", "location_label": "Stockton DC West",
         "loc_type": "DC", "parent_id": "CR-REG-CALIF",
         "street_address": "8200 West Cargo Way", "city_name": "Stockton",
         "state_province": "CA", "postal": "95206", "iso2": "USA",
         "latitude": "37.9577", "longitude": "-121.2908",
         "timezone_iana": "America/Los_Angeles", "opened_on": "01/10/2017"},
        # Brand new — Cresta-only
        {"location_id": "CR-LOC-915", "location_label": "Cresta Brooklyn Hub",
         "loc_type": "Retail Store", "parent_id": "CR-REG-EAST",
         "street_address": "615 Atlantic Ave", "city_name": "Brooklyn",
         "state_province": "NY", "postal": "11217", "iso2": "US",
         "latitude": "40.6840", "longitude": "-73.9772",
         "timezone_iana": "America/New_York", "opened_on": "03/02/2023"},
    ]

    _write_csv(OUTDIR / "location__lumora.csv", lumora_locations)
    _write_csv(OUTDIR / "location__cresta.csv", cresta_locations)


# ---------------------------------------------------------------------------
# EMPLOYEE — sources: Quanton Industrial HRIS + IAM directory
# ---------------------------------------------------------------------------


def gen_employees() -> None:
    quanton_hris = [
        {"emp_no": "Q-EMP-10001", "first": "Devanshi", "last": "Krishnamurthy",
         "preferred": "Dev", "work_email": "dev.k@quanton.example",
         "title": "Senior MDM Architect", "dept": "Data & Analytics",
         "manager_emp": "Q-EMP-10042", "type": "FULL_TIME", "status": "ACTIVE",
         "loc_code": "HF-OFF-MAIN", "hired": "2018-03-12"},
        {"emp_no": "Q-EMP-10042", "first": "Anouk", "last": "Pellegrini",
         "preferred": "", "work_email": "a.pellegrini@quanton.example",
         "title": "VP Data Engineering", "dept": "Data & Analytics",
         "manager_emp": "", "type": "FULL_TIME", "status": "ACTIVE",
         "loc_code": "HF-OFF-MAIN", "hired": "2014-09-01"},
        {"emp_no": "Q-EMP-10117", "first": "Idris", "last": "Halim",
         "preferred": "", "work_email": "idris.halim@quanton.example",
         "title": "Data Steward — Asset", "dept": "Data Governance",
         "manager_emp": "Q-EMP-10001", "type": "FULL_TIME", "status": "ACTIVE",
         "loc_code": "HF-PLT-NORTH", "hired": "2022-01-17"},
        {"emp_no": "Q-EMP-10204", "first": "Renske", "last": "Vaarwerk",
         "preferred": "", "work_email": "r.vaarwerk@quanton.example",
         "title": "Contract Data Engineer", "dept": "Data & Analytics",
         "manager_emp": "Q-EMP-10042", "type": "CONTRACT", "status": "ACTIVE",
         "loc_code": "HF-OFF-MAIN", "hired": "2024-08-05"},
    ]

    quanton_iam = [
        # Same as Q-EMP-10001 — IAM-only fields
        {"username": "dkrishnamurthy", "display_name": "Krishnamurthy, Devanshi",
         "email": "dev.k@quanton.example", "department": "Data and Analytics",
         "title_in_iam": "Sr. MDM Architect", "iam_status": "Enabled",
         "manager_username": "apellegrini",
         "office": "Main Office", "started": "12-Mar-2018"},
        # Same as Q-EMP-10042
        {"username": "apellegrini", "display_name": "Pellegrini, Anouk",
         "email": "a.pellegrini@quanton.example", "department": "Data and Analytics",
         "title_in_iam": "VP, Data Engineering", "iam_status": "Enabled",
         "manager_username": "",
         "office": "Main Office", "started": "01-Sep-2014"},
        # Same as Q-EMP-10117 — typo in last name
        {"username": "ihalim", "display_name": "Halime, Idris",
         "email": "idris.halim@quanton.example", "department": "Data Governance",
         "title_in_iam": "Data Steward, Assets", "iam_status": "Enabled",
         "manager_username": "dkrishnamurthy",
         "office": "Plant North", "started": "17-Jan-2022"},
        # IAM has someone HRIS doesn't (offboarded but IAM not deprovisioned)
        {"username": "ngustafson", "display_name": "Gustafson, Niels",
         "email": "niels.g@quanton.example", "department": "Operations",
         "title_in_iam": "Operations Lead", "iam_status": "Disabled",
         "manager_username": "",
         "office": "Plant South", "started": "11-Feb-2017"},
    ]

    _write_csv(OUTDIR / "employee__quanton_hris.csv", quanton_hris)
    _write_csv(OUTDIR / "employee__quanton_iam.csv", quanton_iam)


# ---------------------------------------------------------------------------
# COUNTERPARTY — sources: Aldermere Capital + Verity Banking
# ---------------------------------------------------------------------------


def gen_counterparties() -> None:
    aldermere = [
        {"le_id": "ALD-LE-66781", "lei": "529900T8BM49AURSDO55",
         "legal_name": "Wattlebrook Holdings Limited", "trade_name": "Wattlebrook",
         "type": "CORPORATE", "role": "BOTH", "parent_le": "",
         "ultimate_parent_le": "", "country_of_incorp": "GB",
         "incorp_date": "2002-04-15", "kyc_last": "2025-11-02",
         "sanctions_status": "clear"},
        {"le_id": "ALD-LE-66782", "lei": "549300CPMUKQOTM5KS66",
         "legal_name": "Caldera Energy Holdings Inc.", "trade_name": "Caldera Energy",
         "type": "CORPORATE", "role": "VENDOR",
         "parent_le": "ALD-LE-66801", "ultimate_parent_le": "ALD-LE-66801",
         "country_of_incorp": "US", "incorp_date": "1998-11-22",
         "kyc_last": "2025-08-14", "sanctions_status": "clear"},
        {"le_id": "ALD-LE-66801", "lei": "529900HK37PJWMP3D188",
         "legal_name": "Caldera Group Holdings Plc", "trade_name": "Caldera Group",
         "type": "CORPORATE", "role": "INTERNAL", "parent_le": "",
         "ultimate_parent_le": "", "country_of_incorp": "GB",
         "incorp_date": "1985-06-30", "kyc_last": "2025-09-01",
         "sanctions_status": "clear"},
    ]

    verity = [
        # Same as Wattlebrook — slightly different legal name format
        {"counterparty_id": "VTY-CP-9921", "lei_code": "529900T8BM49AURSDO55",
         "legal_entity": "Wattlebrook Holdings Ltd", "alias": "Wattlebrook",
         "cp_type": "Corporate", "function": "Customer & Vendor",
         "parent_id": "", "ultimate_parent": "",
         "incorp_country": "United Kingdom", "incorp_dt": "15/04/2002",
         "kyc_review": "02-Nov-2025", "sanctions": "Clear"},
        # Same as Caldera Energy — but Verity has different parent linkage
        {"counterparty_id": "VTY-CP-9922", "lei_code": "549300CPMUKQOTM5KS66",
         "legal_entity": "Caldera Energy Holdings, Inc.", "alias": "",
         "cp_type": "Corporate", "function": "Vendor",
         "parent_id": "VTY-CP-9924", "ultimate_parent": "VTY-CP-9924",
         "incorp_country": "USA", "incorp_dt": "22/11/1998",
         "kyc_review": "14-Aug-2025", "sanctions": "Clear"},
        # New — Verity-only
        {"counterparty_id": "VTY-CP-9923", "lei_code": "549300SOMETESTCODE12",
         "legal_entity": "Aurelian Macro Fund LP", "alias": "Aurelian Macro",
         "cp_type": "SPV", "function": "Customer", "parent_id": "",
         "ultimate_parent": "", "incorp_country": "Cayman Islands",
         "incorp_dt": "08/06/2019", "kyc_review": "21-Mar-2026",
         "sanctions": "Clear"},
    ]

    _write_csv(OUTDIR / "counterparty__aldermere.csv", aldermere)
    _write_csv(OUTDIR / "counterparty__verity.csv", verity)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    print("Generating dirty sample data for FORGE...")
    gen_customers()
    gen_products()
    gen_vendors()
    gen_assets()
    gen_locations()
    gen_employees()
    gen_counterparties()

    files = sorted(OUTDIR.glob("*.csv"))
    print(f"Wrote {len(files)} CSV files into {OUTDIR}:")
    for f in files:
        print(f"  - {f.name}")


if __name__ == "__main__":
    main()
