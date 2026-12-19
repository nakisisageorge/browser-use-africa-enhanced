"""
Telco USSD Connectors for African mobile operators.

Supports: Safaricom (*100#), MTN (*170#), Airtel (*185#), Orange (*126#)
"""

from typing import Optional
from .base import AfricanConnector, ConnectorConfig, ConnectorResult, ConnectorStatus


class SafaricomUSSDConnector(AfricanConnector):
    """Safaricom Kenya - USSD *100# simulator and M-Pesa integration"""

    NAME = "safaricom_ussd"
    CATEGORY = "telco"
    BASE_URL = "https://www.safaricom.co.ke"
    LOGIN_URL = "https://selfcare.safaricom.co.ke"
    SUPPORTED_COUNTRIES = ["KE"]
    SUPPORTED_CURRENCIES = ["KES"]
    REQUIRED_CREDENTIALS=*** "phone", "pin"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .account", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "ussd_simulate": self._ussd_simulate,
            "check_balance": self._check_balance,
            "buy_airtime": self._buy_airtime,
            "buy_data": self._buy_data,
            "mpesa_services": self._mpesa_services,
            "lip_na_mpesa": self._lip_na_mpesa,
            "fuliza": self._fuliza,
            "m_shwari": self._m_shwari,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _ussd_simulate(self, ussd_code: str = "*100#", **kwargs) -> ConnectorResult:
        """Simulate USSD session."""
        async def _task():
            # Navigate to USSD simulator or self-care portal
            await self.page.goto(f"{self.BASE_URL}/ussd-simulator", wait_until="networkidle")
            await self.fill_form({
                "input[name='ussd_code']": ussd_code,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".ussd-response, .result", timeout=15000)
            response = await self.page.text_content(".ussd-response, .result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"ussd_response": response})

        return await self._retry_operation(_task)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/balance", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _buy_airtime(self, amount: float, phone: Optional[str] = None, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/airtime", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(amount),
                "input[name='phone']": phone or "",
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _buy_data(self, bundle: str, phone: Optional[str] = None, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/data", wait_until="networkidle")
            await self.fill_form({
                "select[name='bundle']": bundle,
                "input[name='phone']": phone or "",
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _mpesa_services(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/mpesa", wait_until="networkidle")
            await self.page.wait_for_selector(".services", timeout=10000)
            services = await self.page.text_content(".services")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"services": services})

        return await self._retry_operation(_task)

    async def _lip_na_mpesa(self, till_number: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/lipa-na-mpesa", wait_until="networkidle")
            await self.fill_form({
                "input[name='till_number']": till_number,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _fuliza(self, action: str = "check_limit", **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/fuliza", wait_until="networkidle")
            await self.fill_form({
                "input[name='action']": action,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _m_shwari(self, action: str = "check_balance", **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/m-shwari", wait_until="networkidle")
            await self.fill_form({
                "input[name='action']": action,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class MTNUSSDConnector(AfricanConnector):
    """MTN (Uganda, Ghana, Nigeria, Rwanda, Zambia, etc.) - USSD *170#"""

    NAME = "mtn_ussd"
    CATEGORY = "telco"
    BASE_URL = "https://www.mtn.co.ug"
    LOGIN_URL = "https://my.mtn.co.ug"
    SUPPORTED_COUNTRIES = ["UG", "GH", "NG", "RW", "ZM", "CI", "CM", "BF", "BJ", "GN", "LR", "SL", "TG"]
    SUPPORTED_CURRENCIES = ["UGX", "GHS", "NGN", "RWF", "ZMW", "XOF"]
    REQUIRED_CREDENTIALS=*** "phone", "pin"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .account", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "ussd_simulate": self._ussd_simulate,
            "check_balance": self._check_balance,
            "momo_services": self._momo_services,
            "buy_airtime": self._buy_airtime,
            "buy_data": self._buy_data,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _ussd_simulate(self, ussd_code: str = "*170#", **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/ussd", wait_until="networkidle")
            await self.fill_form({
                "input[name='ussd_code']": ussd_code,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".ussd-response", timeout=15000)
            response = await self.page.text_content(".ussd-response")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"ussd_response": response})

        return await self._retry_operation(_task)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/balance", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _momo_services(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/momo", wait_until="networkidle")
            await self.page.wait_for_selector(".services", timeout=10000)
            services = await self.page.text_content(".services")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"services": services})

        return await self._retry_operation(_task)

    async def _buy_airtime(self, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/airtime", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _buy_data(self, bundle: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/data", wait_until="networkidle")
            await self.fill_form({
                "select[name='bundle']": bundle,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class AirtelUSSDConnector(AfricanConnector):
    """Airtel (Nigeria, Kenya, Uganda, Tanzania, Rwanda, etc.) - USSD *185#"""

    NAME = "airtel_ussd"
    CATEGORY = "telco"
    BASE_URL = "https://www.airtel.africa"
    LOGIN_URL = "https://selfcare.airtel.africa"
    SUPPORTED_COUNTRIES = ["NG", "KE", "UG", "TZ", "RW", "MW", "ZM", "TD", "GA", "NE", "BF"]
    SUPPORTED_CURRENCIES = ["NGN", "KES", "UGX", "TZS", "RWF", "MWK", "ZMW", "XAF"]
    REQUIRED_CREDENTIALS=*** "phone", "pin"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .account", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "ussd_simulate": self._ussd_simulate,
            "check_balance": self._check_balance,
            "airtel_money": self._airtel_money,
            "buy_airtime": self._buy_airtime,
            "buy_data": self._buy_data,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _ussd_simulate(self, ussd_code: str = "*185#", **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/ussd", wait_until="networkidle")
            await self.fill_form({
                "input[name='ussd_code']": ussd_code,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".ussd-response", timeout=15000)
            response = await self.page.text_content(".ussd-response")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"ussd_response": response})

        return await self._retry_operation(_task)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/balance", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _airtel_money(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/airtel-money", wait_until="networkidle")
            await self.page.wait_for_selector(".services", timeout=10000)
            services = await self.page.text_content(".services")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"services": services})

        return await self._retry_operation(_task)

    async def _buy_airtime(self, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/airtime", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _buy_data(self, bundle: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/data", wait_until="networkidle")
            await self.fill_form({
                "select[name='bundle']": bundle,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class OrangeUSSDConnector(AfricanConnector):
    """Orange (Botswana, Cameroon, Côte d'Ivoire, etc.) - USSD *126#"""

    NAME = "orange_ussd"
    CATEGORY = "telco"
    BASE_URL = "https://www.orange.com"
    LOGIN_URL = "https://www.orange.ci/selfcare"
    SUPPORTED_COUNTRIES = ["BW", "CM", "CI", "ML", "SN", "GN", "MR", "BF", "BJ", "CF", "CD", "GA", "GQ", "KM", "MG", "MU", "RE", "YT"]
    SUPPORTED_CURRENCIES = ["BWP", "XAF", "XOF"]
    REQUIRED_CREDENTIALS=*** "phone", "pin"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .account", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "ussd_simulate": self._ussd_simulate,
            "check_balance": self._check_balance,
            "orange_money": self._orange_money,
            "buy_airtime": self._buy_airtime,
            "buy_data": self._buy_data,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _ussd_simulate(self, ussd_code: str = "*126#", **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/ussd", wait_until="networkidle")
            await self.fill_form({
                "input[name='ussd_code']": ussd_code,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".ussd-response", timeout=15000)
            response = await self.page.text_content(".ussd-response")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"ussd_response": response})

        return await self._retry_operation(_task)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/balance", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _orange_money(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/orange-money", wait_until="networkidle")
            await self.page.wait_for_selector(".services", timeout=10000)
            services = await self.page.text_content(".services")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"services": services})

        return await self._retry_operation(_task)

    async def _buy_airtime(self, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/airtime", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _buy_data(self, bundle: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/data", wait_until="networkidle")
            await self.fill_form({
                "select[name='bundle']": bundle,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)