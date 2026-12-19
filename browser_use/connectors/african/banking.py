"""
Banking Connectors for African banks.

Supports: Equity Bank, KCB, Absa, Stanbic, Standard Bank, GTBank, Access Bank, Zenith Bank
"""

from typing import Optional
from .base import AfricanConnector, ConnectorConfig, ConnectorResult, ConnectorStatus


class EquityBankConnector(AfricanConnector):
    """Equity Bank (Kenya, Uganda, Tanzania, Rwanda, DRC, South Sudan)"""

    NAME = "equity_bank"
    CATEGORY = "banking"
    BASE_URL = "https://equitybank.co.ke"
    LOGIN_URL = "https://equitybank.co.ke/online-banking"
    SUPPORTED_COUNTRIES = ["KE", "UG", "TZ", "RW", "CD", "SS"]
    SUPPORTED_CURRENCIES = ["KES", "UGX", "TZS", "RWF", "CDF", "SSP"]
    REQUIRED_CREDENTIALS = ["password", "pin"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .account-summary", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "check_balance": self._check_balance,
            "transfer": self._transfer,
            "pay_bill": self._pay_bill,
            "buy_airtime": self._buy_airtime,
            "transaction_history": self._transaction_history,
            "mpesa_link": self._mpesa_link,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/accounts", wait_until="networkidle")
            await self.page.wait_for_selector(".balance, .account-balance", timeout=10000)
            balance = await self.page.text_content(".balance, .account-balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transfer(self, account: str, amount: float, reference: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transfer", wait_until="networkidle")
            await self.fill_form({
                "input[name='account']": account,
                "input[name='amount']": str(amount),
                "input[name='reference']": reference,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".confirmation", timeout=15000)
            result = await self.page.text_content(".confirmation")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _pay_bill(self, biller: str, amount: float, reference: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/pay-bill", wait_until="networkidle")
            await self.fill_form({
                "select[name='biller']": biller,
                "input[name='amount']": str(amount),
                "input[name='reference']": reference,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _buy_airtime(self, phone: str, amount: float, network: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/airtime", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
                "select[name='network']": network,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _transaction_history(self, limit: int = 50, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transactions?limit={limit}", wait_until="networkidle")
            await self.page.wait_for_selector(".transactions", timeout=10000)
            transactions = await self.page.text_content(".transactions")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"transactions": transactions})

        return await self._retry_operation(_task)

    async def _mpesa_link(self, phone: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/mpesa-link", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class KCBConnector(AfricanConnector):
    """KCB Bank (Kenya, Uganda, Tanzania, Rwanda, Burundi, South Sudan)"""

    NAME = "kcb"
    CATEGORY = "banking"
    BASE_URL = "https://kcbgroup.com"
    LOGIN_URL = "https://ib.kcbgroup.com"
    SUPPORTED_COUNTRIES = ["KE", "UG", "TZ", "RW", "BI", "SS"]
    SUPPORTED_CURRENCIES = ["KES", "UGX", "TZS", "RWF", "BIF", "SSP"]
    REQUIRED_CREDENTIALS = ["password", "pin"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "check_balance": self._check_balance,
            "transfer": self._transfer,
            "mpesa_transfer": self._mpesa_transfer,
            "pay_bill": self._pay_bill,
            "loan_application": self._loan_application,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/accounts", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transfer(self, account: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transfer", wait_until="networkidle")
            await self.fill_form({
                "input[name='account']": account,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".confirmation", timeout=15000)
            result = await self.page.text_content(".confirmation")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _mpesa_transfer(self, phone: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/mpesa", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _pay_bill(self, biller: str, amount: float, reference: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/paybill", wait_until="networkidle")
            await self.fill_form({
                "select[name='biller']": biller,
                "input[name='amount']": str(amount),
                "input[name='reference']": reference,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _loan_application(self, amount: float, purpose: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/loans/apply", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(amount),
                "input[name='purpose']": purpose,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class AbsaBankConnector(AfricanConnector):
    """Absa Bank (South Africa, Kenya, Botswana, Ghana, Mauritius, Mozambique, etc.)"""

    NAME = "absabank"
    CATEGORY = "banking"
    BASE_URL = "https://www.absa.africa"
    LOGIN_URL = "https://www.absa.africa/online-banking"
    SUPPORTED_COUNTRIES = ["ZA", "KE", "BW", "GH", "MU", "MZ", "SZ", "TZ", "UG", "ZM"]
    SUPPORTED_CURRENCIES = ["ZAR", "KES", "BWP", "GHS", "MUR", "MZN", "SZL", "TZS", "UGX", "ZMW"]
    REQUIRED_CREDENTIALS = ["password", "pin"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "check_balance": self._check_balance,
            "transfer": self._transfer,
            "pay_bill": self._pay_bill,
            "forex_rates": self._forex_rates,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/accounts", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transfer(self, account: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transfer", wait_until="networkidle")
            await self.fill_form({
                "input[name='account']": account,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".confirmation", timeout=15000)
            result = await self.page.text_content(".confirmation")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _pay_bill(self, biller: str, amount: float, reference: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/paybill", wait_until="networkidle")
            await self.fill_form({
                "select[name='biller']": biller,
                "input[name='amount']": str(amount),
                "input[name='reference']": reference,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _forex_rates(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/forex", wait_until="networkidle")
            await self.page.wait_for_selector(".rates", timeout=10000)
            rates = await self.page.text_content(".rates")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"rates": rates})

        return await self._retry_operation(_task)


class StanbicBankConnector(AfricanConnector):
    """Stanbic Bank / Standard Bank (South Africa, Kenya, Uganda, Tanzania, etc.)"""

    NAME = "stanbic"
    CATEGORY = "banking"
    BASE_URL = "https://www.stanbicbank.co.ke"
    LOGIN_URL = "https://ib.stanbicbank.co.ke"
    SUPPORTED_COUNTRIES = ["KE", "UG", "TZ", "ZA", "BW", "GH", "MU", "MZ", "ZM", "MW"]
    SUPPORTED_CURRENCIES = ["KES", "UGX", "TZS", "ZAR", "BWP", "GHS", "MUR", "MZN", "ZMW", "MWK"]
    REQUIRED_CREDENTIALS = ["password", "pin"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "check_balance": self._check_balance,
            "transfer": self._transfer,
            "pay_bill": self._pay_bill,
            "investment": self._investment,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/accounts", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transfer(self, account: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transfer", wait_until="networkidle")
            await self.fill_form({
                "input[name='account']": account,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".confirmation", timeout=15000)
            result = await self.page.text_content(".confirmation")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _pay_bill(self, biller: str, amount: float, reference: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/paybill", wait_until="networkidle")
            await self.fill_form({
                "select[name='biller']": biller,
                "input[name='amount']": str(amount),
                "input[name='reference']": reference,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _investment(self, product: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/investments", wait_until="networkidle")
            await self.fill_form({
                "select[name='product']": product,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class StandardBankConnector(AfricanConnector):
    """Standard Bank (South Africa, Kenya, Uganda, etc.)"""

    NAME = "standard_bank"
    CATEGORY = "banking"
    BASE_URL = "https://www.standardbank.com"
    LOGIN_URL = "https://ib.standardbank.co.za"
    SUPPORTED_COUNTRIES = ["ZA", "KE", "UG", "TZ", "ZM", "MW", "BW", "MZ", "NA", "LS", "SZ"]
    SUPPORTED_CURRENCIES = ["ZAR", "KES", "UGX", "TZS", "ZMW", "MWK", "BWP", "MZN", "NAD", "LSL", "SZL"]
    REQUIRED_CREDENTIALS = ["password", "pin"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "check_balance": self._check_balance,
            "transfer": self._transfer,
            "pay_bill": self._pay_bill,
            "forex": self._forex,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/accounts", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transfer(self, account: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transfer", wait_until="networkidle")
            await self.fill_form({
                "input[name='account']": account,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".confirmation", timeout=15000)
            result = await self.page.text_content(".confirmation")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _pay_bill(self, biller: str, amount: float, reference: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/paybill", wait_until="networkidle")
            await self.fill_form({
                "select[name='biller']": biller,
                "input[name='amount']": str(amount),
                "input[name='reference']": reference,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _forex(self, from_currency: str, to_currency: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/forex", wait_until="networkidle")
            await self.fill_form({
                "select[name='from']": from_currency,
                "select[name='to']": to_currency,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class GTBankConnector(AfricanConnector):
    """GTBank (Nigeria, Ghana, Kenya, Uganda, Rwanda, etc.)"""

    NAME = "gtbank"
    CATEGORY = "banking"
    BASE_URL = "https://www.gtbank.com"
    LOGIN_URL = "https://ibank.gtbank.com"
    SUPPORTED_COUNTRIES = ["NG", "GH", "KE", "UG", "RW", "CI", "SN", "SL", "LR", "GM", "GN"]
    SUPPORTED_CURRENCIES = ["NGN", "GHS", "KES", "UGX", "RWF", "XOF", "SLL", "LRD", "GMD", "GNF"]
    REQUIRED_CREDENTIALS = ["password", "token"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "check_balance": self._check_balance,
            "transfer": self._transfer,
            "pay_bill": self._pay_bill,
            "cardless_withdrawal": self._cardless_withdrawal,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/accounts", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transfer(self, account: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transfer", wait_until="networkidle")
            await self.fill_form({
                "input[name='account']": account,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".confirmation", timeout=15000)
            result = await self.page.text_content(".confirmation")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _pay_bill(self, biller: str, amount: float, reference: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/paybill", wait_until="networkidle")
            await self.fill_form({
                "select[name='biller']": biller,
                "input[name='amount']": str(amount),
                "input[name='reference']": reference,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _cardless_withdrawal(self, amount: float, phone: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/cardless", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(amount),
                "input[name='phone']": phone,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class AccessBankConnector(AfricanConnector):
    """Access Bank (Nigeria, Ghana, Kenya, etc.)"""

    NAME = "access_bank"
    CATEGORY = "banking"
    BASE_URL = "https://www.accessbankplc.com"
    LOGIN_URL = "https://ibank.accessbankplc.com"
    SUPPORTED_COUNTRIES = ["NG", "GH", "KE", "RW", "ZM", "MW", "BW", "MZ", "CD", "SL", "GA"]
    SUPPORTED_CURRENCIES = ["NGN", "GHS", "KES", "RWF", "ZMW", "MWK", "BWP", "MZN", "CDF", "SLL", "XAF"]
    REQUIRED_CREDENTIALS = ["password", "pin"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "check_balance": self._check_balance,
            "transfer": self._transfer,
            "pay_bill": self._pay_bill,
            "quick_loan": self._quick_loan,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/accounts", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transfer(self, account: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transfer", wait_until="networkidle")
            await self.fill_form({
                "input[name='account']": account,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".confirmation", timeout=15000)
            result = await self.page.text_content(".confirmation")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _pay_bill(self, biller: str, amount: float, reference: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/paybill", wait_until="networkidle")
            await self.fill_form({
                "select[name='biller']": biller,
                "input[name='amount']": str(amount),
                "input[name='reference']": reference,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _quick_loan(self, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/loans/quick", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class ZenithBankConnector(AfricanConnector):
    """Zenith Bank (Nigeria, Ghana, Sierra Leone, Gambia, UK)"""

    NAME = "zenith_bank"
    CATEGORY = "banking"
    BASE_URL = "https://www.zenithbank.com"
    LOGIN_URL = "https://ibank.zenithbank.com"
    SUPPORTED_COUNTRIES = ["NG", "GH", "SL", "GM"]
    SUPPORTED_CURRENCIES = ["NGN", "GHS", "SLL", "GMD"]
    REQUIRED_CREDENTIALS = ["password", "token"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "check_balance": self._check_balance,
            "transfer": self._transfer,
            "pay_bill": self._pay_bill,
            "forex": self._forex,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/accounts", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transfer(self, account: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transfer", wait_until="networkidle")
            await self.fill_form({
                "input[name='account']": account,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".confirmation", timeout=15000)
            result = await self.page.text_content(".confirmation")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _pay_bill(self, biller: str, amount: float, reference: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/paybill", wait_until="networkidle")
            await self.fill_form({
                "select[name='biller']": biller,
                "input[name='amount']": str(amount),
                "input[name='reference']": reference,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _forex(self, from_currency: str, to_currency: str, amount: float, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/forex", wait_until="networkidle")
            await self.fill_form({
                "select[name='from']": from_currency,
                "select[name='to']": to_currency,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)