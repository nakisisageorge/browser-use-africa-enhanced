"""
E-commerce Connectors for African platforms.

Supports: Jumia, Kilimall, Takealot, Konga, Jumia Nigeria
"""

from typing import Optional
from .base import AfricanConnector, ConnectorConfig, ConnectorResult, ConnectorStatus


class JumiaConnector(AfricanConnector):
    """Jumia (Nigeria, Kenya, Egypt, Morocco, Uganda, Tanzania, Ghana, etc.)"""

    NAME = "jumia"
    CATEGORY = "ecommerce"
    BASE_URL = "https://www.jumia.com.ng"
    LOGIN_URL = "https://www.jumia.com.ng/login"
    SUPPORTED_COUNTRIES = ["NG", "KE", "EG", "MA", "UG", "TZ", "GH", "CI", "SN", "CM"]
    SUPPORTED_CURRENCIES = ["NGN", "KES", "EGP", "MAD", "UGX", "TZS", "GHS", "XOF"]
    REQUIRED_CREDENTIALS=*** "email", "password"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".user-menu, .account", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "search_products": self._search_products,
            "get_price": self._get_price,
            "check_availability": self._check_availability,
            "track_order": self._track_order,
            "seller_dashboard": self._seller_dashboard,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _search_products(self, query: str, category: Optional[str] = None, **kwargs) -> ConnectorResult:
        async def _task():
            url = f"{self.BASE_URL}/catalog/?q={query}"
            if category:
                url += f"&category={category}"
            await self.page.goto(url, wait_until="networkidle")
            await self.page.wait_for_selector(".products, .sku", timeout=10000)
            products = await self.page.text_content(".products, .sku")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"products": products})

        return await self._retry_operation(_task)

    async def _get_price(self, product_url: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(product_url, wait_until="networkidle")
            await self.page.wait_for_selector(".price, .product-price", timeout=10000)
            price = await self.page.text_content(".price, .product-price")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"price": price})

        return await self._retry_operation(_task)

    async def _check_availability(self, product_url: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(product_url, wait_until="networkidle")
            await self.page.wait_for_selector(".availability, .stock", timeout=10000)
            availability = await self.page.text_content(".availability, .stock")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"availability": availability})

        return await self._retry_operation(_task)

    async def _track_order(self, order_number: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/track-order/", wait_until="networkidle")
            await self.fill_form({
                "input[name='order_number']": order_number,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".tracking, .result", timeout=15000)
            result = await self.page.text_content(".tracking, .result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"tracking": result})

        return await self._retry_operation(_task)

    async def _seller_dashboard(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/sellercenter/", wait_until="networkidle")
            await self.page.wait_for_selector(".dashboard", timeout=10000)
            dashboard = await self.page.text_content(".dashboard")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"dashboard": dashboard})

        return await self._retry_operation(_task)


class KilimallConnector(AfricanConnector):
    """Kilimall (Kenya, Uganda, Nigeria)"""

    NAME = "kilimall"
    CATEGORY = "ecommerce"
    BASE_URL = "https://www.kilimall.co.ke"
    LOGIN_URL = "https://www.kilimall.co.ke/login"
    SUPPORTED_COUNTRIES = ["KE", "UG", "NG"]
    SUPPORTED_CURRENCIES = ["KES", "UGX", "NGN"]
    REQUIRED_CREDENTIALS=*** "email", "password"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".user-center, .account", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "search_products": self._search_products,
            "get_price": self._get_price,
            "track_order": self._track_order,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _search_products(self, query: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/search?q={query}", wait_until="networkidle")
            await self.page.wait_for_selector(".goods-list, .products", timeout=10000)
            products = await self.page.text_content(".goods-list, .products")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"products": products})

        return await self._retry_operation(_task)

    async def _get_price(self, product_url: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(product_url, wait_until="networkidle")
            await self.page.wait_for_selector(".price", timeout=10000)
            price = await self.page.text_content(".price")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"price": price})

        return await self._retry_operation(_task)

    async def _track_order(self, order_number: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/order/track", wait_until="networkidle")
            await self.fill_form({
                "input[name='order_sn']": order_number,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"tracking": result})

        return await self._retry_operation(_task)


class TakealotConnector(AfricanConnector):
    """Takealot (South Africa)"""

    NAME = "takealot"
    CATEGORY = "ecommerce"
    BASE_URL = "https://www.takealot.com"
    LOGIN_URL = "https://www.takealot.com/login"
    SUPPORTED_COUNTRIES = ["ZA"]
    SUPPORTED_CURRENCIES = ["ZAR"]
    REQUIRED_CREDENTIALS=*** "email", "password"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".account-menu, .user", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "search_products": self._search_products,
            "get_price": self._get_price,
            "track_order": self._track_order,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _search_products(self, query: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/search?q={query}", wait_until="networkidle")
            await self.page.wait_for_selector(".product-card, .products", timeout=10000)
            products = await self.page.text_content(".product-card, .products")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"products": products})

        return await self._retry_operation(_task)

    async def _get_price(self, product_url: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(product_url, wait_until="networkidle")
            await self.page.wait_for_selector(".price, .buybox-price", timeout=10000)
            price = await self.page.text_content(".price, .buybox-price")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"price": price})

        return await self._retry_operation(_task)

    async def _track_order(self, order_number: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/orders/{order_number}", wait_until="networkidle")
            await self.page.wait_for_selector(".order-tracking", timeout=15000)
            tracking = await self.page.text_content(".order-tracking")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"tracking": tracking})

        return await self._retry_operation(_task)


class KongaConnector(AfricanConnector):
    """Konga (Nigeria)"""

    NAME = "konga"
    CATEGORY = "ecommerce"
    BASE_URL = "https://www.konga.com"
    LOGIN_URL = "https://www.konga.com/login"
    SUPPORTED_COUNTRIES = ["NG"]
    SUPPORTED_CURRENCIES = ["NGN"]
    REQUIRED_CREDENTIALS=*** "email", "password"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".account, .user-menu", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "search_products": self._search_products,
            "get_price": self._get_price,
            "track_order": self._track_order,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _search_products(self, query: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/search?search={query}", wait_until="networkidle")
            await self.page.wait_for_selector(".product-list, .products", timeout=10000)
            products = await self.page.text_content(".product-list, .products")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"products": products})

        return await self._retry_operation(_task)

    async def _get_price(self, product_url: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(product_url, wait_until="networkidle")
            await self.page.wait_for_selector(".price, .product-price", timeout=10000)
            price = await self.page.text_content(".price, .product-price")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"price": price})

        return await self._retry_operation(_task)

    async def _track_order(self, order_number: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/orders/track", wait_until="networkidle")
            await self.fill_form({
                "input[name='order_number']": order_number,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"tracking": result})

        return await self._retry_operation(_task)


class JumiaNigeriaConnector(AfricanConnector):
    """Jumia Nigeria - specific marketplace features"""

    NAME = "jumia_nigeria"
    CATEGORY = "ecommerce"
    BASE_URL = "https://www.jumia.com.ng"
    LOGIN_URL = "https://www.jumia.com.ng/login"
    SUPPORTED_COUNTRIES = ["NG"]
    SUPPORTED_CURRENCIES = ["NGN"]
    REQUIRED_CREDENTIALS=*** "email", "password"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".user-menu, .account", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "search_products": self._search_products,
            "flash_sales": self._flash_sales,
            "jumia_pay": self._jumia_pay,
            "seller_center": self._seller_center,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _search_products(self, query: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/catalog/?q={query}", wait_until="networkidle")
            await self.page.wait_for_selector(".sku, .products", timeout=10000)
            products = await self.page.text_content(".sku, .products")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"products": products})

        return await self._retry_operation(_task)

    async def _flash_sales(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/flash-sales/", wait_until="networkidle")
            await self.page.wait_for_selector(".flash-sales, .products", timeout=10000)
            sales = await self.page.text_content(".flash-sales, .products")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"flash_sales": sales})

        return await self._retry_operation(_task)

    async def _jumia_pay(self, amount: float, phone: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/jumia-pay/", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(amount),
                "input[name='phone']": phone,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _seller_center(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/sellercenter/", wait_until="networkidle")
            await self.page.wait_for_selector(".dashboard", timeout=10000)
            dashboard = await self.page.text_content(".dashboard")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"dashboard": dashboard})

        return await self._retry_operation(_task)