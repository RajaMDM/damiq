"""
Canonical domain models for the MDM Blueprint.

These are the *target* (mastered) models — the shape of the golden record.
Source systems will have variations of these fields with different names,
formats, and completeness. Stage 01 (Integration) is responsible for mapping
source schemas onto these canonical models.

Every model carries metadata that survives mastering: provenance (which sources
contributed), confidence (how sure we are), and lineage (how the record was
formed).

This blueprint deliberately includes NON-TRADITIONAL MDM domains alongside the
classic ones, because the under-mastered domains (Asset, Location, Employee,
Counterparty) are where most enterprises actually bleed value.

Domains in this module:
- Customer            (traditional)
- Product             (traditional)
- Vendor              (traditional)
- Asset / Equipment   (non-traditional, featured)
- Location / Site     (non-traditional, featured)
- Employee            (non-traditional, featured)
- Counterparty        (non-traditional, featured)

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


# ===========================================================================
# Shared metadata — every mastered record carries this
# ===========================================================================


class RecordStatus(str, Enum):
    """Lifecycle status of a mastered record."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    MERGED = "merged"
    SUPPRESSED = "suppressed"


class MasterMetadata(BaseModel):
    """Provenance, lineage, and confidence metadata for any mastered record."""

    master_id: str = Field(..., description="Stable cross-system identifier")
    source_systems: list[str] = Field(
        default_factory=list, description="Source systems that contributed to this record"
    )
    source_record_ids: dict[str, list[str]] = Field(
        default_factory=dict, description="Source-system IDs keyed by source name"
    )
    match_confidence: float = Field(
        default=1.0, ge=0.0, le=1.0,
        description="Confidence the contributing records are the same entity",
    )
    last_mastered_at: datetime = Field(default_factory=datetime.utcnow)
    status: RecordStatus = Field(default=RecordStatus.ACTIVE)
    merged_into: Optional[str] = Field(
        default=None,
        description="Master ID this record was merged into (if status=merged)",
    )

    model_config = ConfigDict(use_enum_values=True)


class Address(BaseModel):
    """Reusable address — used by Customer, Vendor, Location, Counterparty."""

    line_1: Optional[str] = None
    line_2: Optional[str] = None
    city: Optional[str] = None
    region: Optional[str] = None  # state / province
    postal_code: Optional[str] = None
    country: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


# ===========================================================================
# 1. Customer (traditional)
# ===========================================================================


class CustomerType(str, Enum):
    INDIVIDUAL = "individual"
    BUSINESS = "business"


class Customer(BaseModel):
    """Canonical Customer (golden record)."""

    metadata: MasterMetadata
    customer_type: CustomerType = Field(default=CustomerType.INDIVIDUAL)
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    legal_business_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    primary_address: Optional[Address] = None
    additional_addresses: list[Address] = Field(default_factory=list)
    loyalty_id: Optional[str] = None
    consent_marketing: Optional[bool] = None

    @field_validator("phone")
    @classmethod
    def _normalize_phone(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return "".join(ch for ch in v if ch.isdigit() or ch == "+")


# ===========================================================================
# 2. Product (traditional)
# ===========================================================================


class ProductLifecycle(str, Enum):
    NEW = "new"
    ACTIVE = "active"
    DISCONTINUED = "discontinued"
    SEASONAL = "seasonal"


class Product(BaseModel):
    """Canonical Product (golden record)."""

    metadata: MasterMetadata
    sku: str
    name: str
    description: Optional[str] = None
    brand: Optional[str] = None
    category: Optional[str] = None
    sub_category: Optional[str] = None
    unit_of_measure: Optional[str] = None
    list_price: Optional[float] = Field(default=None, ge=0.0)
    currency: Optional[str] = Field(default=None, description="ISO 4217")
    lifecycle: ProductLifecycle = Field(default=ProductLifecycle.ACTIVE)
    attributes: dict[str, str] = Field(default_factory=dict)


# ===========================================================================
# 3. Vendor (traditional)
# ===========================================================================


class VendorTier(str, Enum):
    STRATEGIC = "strategic"
    PREFERRED = "preferred"
    APPROVED = "approved"
    UNAPPROVED = "unapproved"


class Vendor(BaseModel):
    """Canonical Vendor (golden record)."""

    metadata: MasterMetadata
    legal_name: str
    trading_name: Optional[str] = None
    tax_id: Optional[str] = None
    duns_number: Optional[str] = None
    primary_address: Optional[Address] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    tier: VendorTier = Field(default=VendorTier.APPROVED)
    onboarded_at: Optional[date] = None


# ===========================================================================
# 4. Asset / Equipment (NON-TRADITIONAL — FEATURED)
# ===========================================================================


class AssetClass(str, Enum):
    """Top-level asset class — drives how the asset is mastered and depreciated."""

    INDUSTRIAL = "industrial"          # production line equipment
    IT = "it"                          # servers, laptops, network gear
    FACILITY = "facility"              # HVAC, generators, building systems
    FLEET = "fleet"                    # vehicles
    INSTRUMENT = "instrument"          # lab / measurement
    OFFICE = "office"                  # desks, printers


class AssetLifecycleState(str, Enum):
    """Lifecycle states drive maintenance, depreciation, and decommissioning logic."""

    PLANNED = "planned"
    ORDERED = "ordered"
    INSTALLED = "installed"
    OPERATIONAL = "operational"
    UNDER_MAINTENANCE = "under_maintenance"
    DECOMMISSIONED = "decommissioned"
    DISPOSED = "disposed"


class Asset(BaseModel):
    """
    Canonical Asset (golden record).

    Asset MDM is hierarchical: a 'turbine' contains 'blades', a 'data center
    rack' contains 'servers'. The `parent_asset_id` field captures that.
    """

    metadata: MasterMetadata
    asset_tag: str = Field(..., description="Mastered, human-readable asset identifier")
    serial_number: Optional[str] = None
    name: str
    description: Optional[str] = None
    asset_class: AssetClass
    asset_type: Optional[str] = Field(default=None, description="Sub-class, e.g. 'centrifugal pump'")
    manufacturer: Optional[str] = None
    model_number: Optional[str] = None
    parent_asset_id: Optional[str] = Field(default=None, description="Master ID of containing asset")
    location_id: Optional[str] = Field(default=None, description="Master ID of Location")
    custodian_employee_id: Optional[str] = Field(default=None, description="Master ID of Employee")
    lifecycle_state: AssetLifecycleState = Field(default=AssetLifecycleState.OPERATIONAL)
    install_date: Optional[date] = None
    decommission_date: Optional[date] = None
    purchase_cost: Optional[Decimal] = None
    currency: Optional[str] = None
    criticality: Optional[str] = Field(default=None, description="business criticality, e.g. 'high'")
    attributes: dict[str, str] = Field(default_factory=dict)

    model_config = ConfigDict(use_enum_values=True)


# ===========================================================================
# 5. Location / Site (NON-TRADITIONAL — FEATURED)
# ===========================================================================


class LocationType(str, Enum):
    HEADQUARTERS = "headquarters"
    REGIONAL_OFFICE = "regional_office"
    STORE = "store"
    DISTRIBUTION_CENTER = "distribution_center"
    WAREHOUSE = "warehouse"
    PLANT = "plant"
    DATA_CENTER = "data_center"
    SERVICE_POINT = "service_point"


class Location(BaseModel):
    """
    Canonical Location (golden record).

    Locations form a hierarchy: country → region → city → site → sub-site.
    Geospatial fields enable proximity-based mastering of near-duplicates.
    """

    metadata: MasterMetadata
    location_code: str = Field(..., description="Mastered, human-readable site code")
    name: str
    location_type: LocationType
    parent_location_id: Optional[str] = Field(default=None, description="Master ID of parent location")
    address: Address
    region_owner: Optional[str] = Field(default=None, description="Operating region or business unit")
    timezone: Optional[str] = None
    operational_since: Optional[date] = None

    model_config = ConfigDict(use_enum_values=True)


# ===========================================================================
# 6. Employee / Workforce (NON-TRADITIONAL — FEATURED)
# ===========================================================================


class EmployeeStatus(str, Enum):
    ACTIVE = "active"
    ON_LEAVE = "on_leave"
    TERMINATED = "terminated"
    RETIRED = "retired"
    CONTRACTOR = "contractor"


class EmploymentType(str, Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERN = "intern"


class Employee(BaseModel):
    """
    Canonical Employee (golden record).

    Employee MDM has high PII sensitivity, frequent role changes, and is
    fragmented across HRIS, payroll, IAM, badging, and time/attendance.
    """

    metadata: MasterMetadata
    employee_number: str = Field(..., description="Mastered employee number")
    iam_username: Optional[str] = None
    first_name: str
    last_name: str
    preferred_name: Optional[str] = None
    work_email: Optional[EmailStr] = None
    personal_email: Optional[EmailStr] = None
    work_phone: Optional[str] = None
    job_title: Optional[str] = None
    department: Optional[str] = None
    manager_employee_id: Optional[str] = Field(default=None, description="Master ID of manager")
    employment_type: EmploymentType = Field(default=EmploymentType.FULL_TIME)
    status: EmployeeStatus = Field(default=EmployeeStatus.ACTIVE)
    primary_location_id: Optional[str] = Field(default=None, description="Master ID of Location")
    hire_date: Optional[date] = None
    termination_date: Optional[date] = None

    model_config = ConfigDict(use_enum_values=True)


# ===========================================================================
# 7. Counterparty / Legal Entity (NON-TRADITIONAL — FEATURED)
# ===========================================================================


class CounterpartyType(str, Enum):
    CORPORATE = "corporate"
    INSTITUTION = "institution"
    SOVEREIGN = "sovereign"
    INDIVIDUAL = "individual"
    SPV = "spv"


class CounterpartyRole(str, Enum):
    """A counterparty can play multiple roles — CUSTOMER, VENDOR, BOTH, etc."""

    CUSTOMER = "customer"
    VENDOR = "vendor"
    BOTH = "both"
    INTERNAL = "internal"


class Counterparty(BaseModel):
    """
    Canonical Counterparty / Legal Entity (golden record).

    Counterparty MDM is regulated, hierarchy-heavy (ultimate parent resolution),
    and unified across credit, KYC, AML, sanctions, and trading workflows.
    """

    metadata: MasterMetadata
    legal_entity_id: str = Field(..., description="Mastered legal entity identifier (e.g. internal LE-ID)")
    lei: Optional[str] = Field(default=None, description="Legal Entity Identifier (ISO 17442)")
    legal_name: str
    trading_name: Optional[str] = None
    counterparty_type: CounterpartyType
    role: CounterpartyRole = Field(default=CounterpartyRole.CUSTOMER)
    parent_legal_entity_id: Optional[str] = None
    ultimate_parent_legal_entity_id: Optional[str] = None
    country_of_incorporation: Optional[str] = None
    incorporation_date: Optional[date] = None
    registered_address: Optional[Address] = None
    sanctions_status: Optional[str] = Field(default="clear", description="clear / hit / pending_review")
    kyc_last_reviewed: Optional[date] = None

    model_config = ConfigDict(use_enum_values=True)


# ===========================================================================
# Source-side records (intentionally permissive — sources are messy)
# ===========================================================================


class SourceRecord(BaseModel):
    """
    Loose envelope for any record arriving from a source system.

    Source records are intentionally schemaless — `payload` holds the raw
    fields as they came from the source. Stage 01 maps these onto canonical
    domain models.
    """

    source_system: str
    source_record_id: str
    received_at: datetime = Field(default_factory=datetime.utcnow)
    payload: dict[str, str | int | float | bool | None]

    model_config = ConfigDict(arbitrary_types_allowed=True)


# ===========================================================================
# Domain registry — drives generic stage code
# ===========================================================================


DOMAIN_REGISTRY: dict[str, type[BaseModel]] = {
    "customer": Customer,
    "product": Product,
    "vendor": Vendor,
    "asset": Asset,
    "location": Location,
    "employee": Employee,
    "counterparty": Counterparty,
}
