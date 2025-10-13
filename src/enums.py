from enum import Enum


class Country(str, Enum):
    RU = "RU"
    BY = "BY"
    ARM = "ARM"
    KZ = "KZ"
    KG = "KG"


class Taxation(str, Enum):
    NDS = "NDS"
    NON_NDS = "NON_NDS"
    OSNO = "OSNO"
    USN = "USN"
    ESHN = "ESHN"
    PSN = "PSN"
    NPD = "NPD"
    AUSN = "AUSN"


class CompanyStatus(str, Enum):
    NOT_VERIFIED = "NOT_VERIFIED"
    REVIEW = "REVIEW"
    VERIFIED = "VERIFIED"
