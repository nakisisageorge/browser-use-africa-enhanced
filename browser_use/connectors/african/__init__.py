"""
African Website Connectors for browser-use.

Pre-built automation scripts for African websites including:
- Mobile Money: M-Pesa Daraja, MTN MoMo, Airtel Money, Orange Money, Flutterwave, Paystack, Wave, EcoCash
- Banking: Equity Bank, KCB, Absa, Stanbic, Standard Bank, GTBank, Access Bank, Zenith Bank
- Government: eCitizen (Kenya), NIN/NIMC (Nigeria), Ghana.gov, Rwanda Irembo, SA Home Affairs
- E-commerce: Jumia, Kilimall, Takealot, Konga, Jumia Nigeria
- Telco USSD: *100# (Safaricom), *170# (MTN), *185# (Airtel), *126# (Orange) simulators
"""

from .base import AfricanConnector, ConnectorConfig, ConnectorResult
from .mobile_money import (
    MPesaDarajaConnector,
    MTNMoMoConnector,
    AirtelMoneyConnector,
    OrangeMoneyConnector,
    FlutterwaveConnector,
    PaystackConnector,
    WaveConnector,
    EcoCashConnector,
)
from .banking import (
    EquityBankConnector,
    KCBConnector,
    AbsaBankConnector,
    StanbicBankConnector,
    StandardBankConnector,
    GTBankConnector,
    AccessBankConnector,
    ZenithBankConnector,
)
from .government import (
    ECitizenKenyaConnector,
    NINNigeriaConnector,
    GhanaGovConnector,
    RwandaIremboConnector,
    SAHomeAffairsConnector,
)
from .ecommerce import (
    JumiaConnector,
    KilimallConnector,
    TakealotConnector,
    KongaConnector,
    JumiaNigeriaConnector,
)
from .telco import (
    SafaricomUSSDConnector,
    MTNUSSDConnector,
    AirtelUSSDConnector,
    OrangeUSSDConnector,
)

__all__ = [
    "AfricanConnector",
    "ConnectorConfig",
    "ConnectorResult",
    "MPesaDarajaConnector",
    "MTNMoMoConnector",
    "AirtelMoneyConnector",
    "OrangeMoneyConnector",
    "FlutterwaveConnector",
    "PaystackConnector",
    "WaveConnector",
    "EcoCashConnector",
    "EquityBankConnector",
    "KCBConnector",
    "AbsaBankConnector",
    "StanbicBankConnector",
    "StandardBankConnector",
    "GTBankConnector",
    "AccessBankConnector",
    "ZenithBankConnector",
    "ECitizenKenyaConnector",
    "NINNigeriaConnector",
    "GhanaGovConnector",
    "RwandaIremboConnector",
    "SAHomeAffairsConnector",
    "JumiaConnector",
    "KilimallConnector",
    "TakealotConnector",
    "KongaConnector",
    "JumiaNigeriaConnector",
    "SafaricomUSSDConnector",
    "MTNUSSDConnector",
    "AirtelUSSDConnector",
    "OrangeUSSDConnector",
]

# Connector registry for easy discovery
CONNECTOR_REGISTRY = {
    "mobile_money": {
        "mpesa_daraja": MPesaDarajaConnector,
        "mtn_momo": MTNMoMoConnector,
        "airtel_money": AirtelMoneyConnector,
        "orange_money": OrangeMoneyConnector,
        "flutterwave": FlutterwaveConnector,
        "paystack": PaystackConnector,
        "wave": WaveConnector,
        "ecocash": EcoCashConnector,
    },
    "banking": {
        "equity_bank": EquityBankConnector,
        "kcb": KCBConnector,
        "absabank": AbsaBankConnector,
        "stanbic": StanbicBankConnector,
        "standard_bank": StandardBankConnector,
        "gtbank": GTBankConnector,
        "access_bank": AccessBankConnector,
        "zenith_bank": ZenithBankConnector,
    },
    "government": {
        "ecitizen_kenya": ECitizenKenyaConnector,
        "nin_nigeria": NINNigeriaConnector,
        "ghana_gov": GhanaGovConnector,
        "rwanda_irembo": RwandaIremboConnector,
        "sa_home_affairs": SAHomeAffairsConnector,
    },
    "ecommerce": {
        "jumia": JumiaConnector,
        "kilimall": KilimallConnector,
        "takealot": TakealotConnector,
        "konga": KongaConnector,
        "jumia_nigeria": JumiaNigeriaConnector,
    },
    "telco": {
        "safaricom_ussd": SafaricomUSSDConnector,
        "mtn_ussd": MTNUSSDConnector,
        "airtel_ussd": AirtelUSSDConnector,
        "orange_ussd": OrangeUSSDConnector,
    },
}


def get_connector(category: str, name: str) -> type:
    """Get a connector class by category and name."""
    return CONNECTOR_REGISTRY.get(category, {}).get(name)


def list_connectors() -> dict:
    """List all available connectors by category."""
    return {cat: list(conns.keys()) for cat, conns in CONNECTOR_REGISTRY.items()}