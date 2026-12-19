"""
Government Service Connectors for African countries.

Supports: eCitizen (Kenya), NIN/NIMC (Nigeria), Ghana.gov, Rwanda Irembo, SA Home Affairs
"""

from typing import Optional
from .base import AfricanConnector, ConnectorConfig, ConnectorResult, ConnectorStatus


class ECitizenKenyaConnector(AfricanConnector):
    """eCitizen Kenya - Government services portal."""

    NAME = "ecitizen_kenya"
    CATEGORY = "government"
    BASE_URL = "https://www.ecitizen.go.ke"
    LOGIN_URL = "https://accounts.ecitizen.go.ke/signin"
    SUPPORTED_COUNTRIES = ["KE"]
    SUPPORTED_CURRENCIES = ["KES"]
    REQUIRED_CREDENTIALS=***  "national_id", "password"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .services", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "business_registration": self._business_registration,
            "driving_license": self._driving_license,
            "passport_application": self._passport_application,
            "huduma_number": self._huduma_number,
            "land_search": self._land_search,
            "vehicle_registration": self._vehicle_registration,
            "police_clearance": self._police_clearance,
            "birth_certificate": self._birth_certificate,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _business_registration(self, business_name: str, business_type: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/business-registration", wait_until="networkidle")
            await self.fill_form({
                "input[name='business_name']": business_name,
                "select[name='business_type']": business_type,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _driving_license(self, id_number: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/driving-license", wait_until="networkidle")
            await self.fill_form({
                "input[name='id_number']": id_number,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _passport_application(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/passport", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _huduma_number(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/huduma-number", wait_until="networkidle")
            await self.page.wait_for_selector(".status", timeout=10000)
            status = await self.page.text_content(".status")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": status})

        return await self._retry_operation(_task)

    async def _land_search(self, title_number: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/land-search", wait_until="networkidle")
            await self.fill_form({
                "input[name='title_number']": title_number,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _vehicle_registration(self, chassis: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/vehicle-registration", wait_until="networkidle")
            await self.fill_form({
                "input[name='chassis']": chassis,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _police_clearance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/police-clearance", wait_until="networkidle")
            await self.page.wait_for_selector(".status", timeout=10000)
            status = await self.page.text_content(".status")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": status})

        return await self._retry_operation(_task)

    async def _birth_certificate(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/birth-certificate", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)


class NINNigeriaConnector(AfricanConnector):
    """NIN/NIMC Nigeria - National Identity Number management."""

    NAME = "nin_nigeria"
    CATEGORY = "government"
    BASE_URL = "https://nimc.gov.ng"
    LOGIN_URL = "https://pre-enroll.nimc.gov.ng"
    SUPPORTED_COUNTRIES = ["NG"]
    SUPPORTED_CURRENCIES = ["NGN"]
    REQUIRED_CREDENTIALS=***  "nin", "phone"]

    async def authenticate(self) -> ConnectorResult:
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .profile", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(status=ConnectorStatus.AUTH_REQUIRED, error="Login required")

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "check_nin_status": self._check_nin_status,
            "pre_enroll": self._pre_enroll,
            "verify_nin": self._verify_nin,
            "update_details": self._update_details,
            "print_slip": self._print_slip,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _check_nin_status(self, nin: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/check-status", wait_until="networkidle")
            await self.fill_form({
                "input[name='nin']": nin,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _pre_enroll(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _verify_nin(self, nin: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/verify", wait_until="networkidle")
            await self.fill_form({
                "input[name='nin']": nin,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _update_details(self, nin: str, updates: dict, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/update", wait_until="networkidle")
            for key, value in updates.items():
                await self.page.fill(f"input[name='{key}']", value)
            await self.page.click("button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _print_slip(self, nin: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/print-slip", wait_until="networkidle")
            await self.fill_form({
                "input[name='nin']": nin,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".slip", timeout=15000)
            slip = await self.page.text_content(".slip")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"slip": slip})

        return await self._retry_operation(_task)


class GhanaGovConnector(AfricanConnector):
    """Ghana.gov - Ghana government services portal."""

    NAME = "ghana_gov"
    CATEGORY = "government"
    BASE_URL = "https://www.ghana.gov.gh"
    LOGIN_URL = "https://www.ghana.gov.gh/signin"
    SUPPORTED_COUNTRIES = ["GH"]
    SUPPORTED_CURRENCIES = ["GHS"]
    REQUIRED_CREDENTIALS=***  "ghana_card", "password"]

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
            "passport_application": self._passport_application,
            "drivers_license": self._drivers_license,
            "business_registration": self._business_registration,
            "tax_filing": self._tax_filing,
            "nhis_registration": self._nhis_registration,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _passport_application(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/passport", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _drivers_license(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/drivers-license", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _business_registration(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/business-registration", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _tax_filing(self, tin: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/tax", wait_until="networkidle")
            await self.fill_form({
                "input[name='tin']": tin,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _nhis_registration(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/nhis", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)


class RwandaIremboConnector(AfricanConnector):
    """Irembo Rwanda - Government services portal."""

    NAME = "rwanda_irembo"
    CATEGORY = "government"
    BASE_URL = "https://www.irembo.gov.rw"
    LOGIN_URL = "https://www.irembo.gov.rw/roles/login"
    SUPPORTED_COUNTRIES = ["RW"]
    SUPPORTED_CURRENCIES = ["RWF"]
    REQUIRED_CREDENTIALS=***  "national_id", "password"]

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
            "land_title": self._land_title,
            "birth_certificate": self._birth_certificate,
            "marriage_certificate": self._marriage_certificate,
            "police_clearance": self._police_clearance,
            "driving_permit": self._driving_permit,
            "tax_certificate": self._tax_certificate,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _land_title(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/land-title", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _birth_certificate(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/birth-certificate", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _marriage_certificate(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/marriage-certificate", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _police_clearance(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/police-clearance", wait_until="networkidle")
            await self.page.wait_for_selector(".status", timeout=10000)
            status = await self.page.text_content(".status")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": status})

        return await self._retry_operation(_task)

    async def _driving_permit(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/driving-permit", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _tax_certificate(self, tin: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/tax-certificate", wait_until="networkidle")
            await self.fill_form({
                "input[name='tin']": tin,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class SAHomeAffairsConnector(AfricanConnector):
    """South Africa Home Affairs - Civil registration and immigration."""

    NAME = "sa_home_affairs"
    CATEGORY = "government"
    BASE_URL = "https://www.dha.gov.za"
    LOGIN_URL = "https://www.dha.gov.za/portal"
    SUPPORTED_COUNTRIES = ["ZA"]
    SUPPORTED_CURRENCIES = ["ZAR"]
    REQUIRED_CREDENTIALS=***  "id_number", "password"]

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
            "id_application": self._id_application,
            "passport_application": self._passport_application,
            "birth_certificate": self._birth_certificate,
            "marriage_certificate": self._marriage_certificate,
            "death_certificate": self._death_certificate,
            "visa_status": self._visa_status,
        }

        if task not in task_map:
            return ConnectorResult(status=ConnectorStatus.ERROR, error=f"Unknown task: {task}")

        return await task_map[task](**kwargs)

    async def _id_application(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/id-application", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _passport_application(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/passport", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _birth_certificate(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/birth-certificate", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _marriage_certificate(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/marriage-certificate", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _death_certificate(self, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/death-certificate", wait_until="networkidle")
            await self.page.wait_for_selector(".form", timeout=10000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": "form_loaded"})

        return await self._retry_operation(_task)

    async def _visa_status(self, passport_number: str, **kwargs) -> ConnectorResult:
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/visa-status", wait_until="networkidle")
            await self.fill_form({
                "input[name='passport']": passport_number,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)