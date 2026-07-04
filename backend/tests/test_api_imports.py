import importlib
import os
import pkgutil
import unittest


os.environ.setdefault(
    "JWT_SECRET_KEY",
    "test-release-validation-secret-key-000000000000",
)


class ApiImportTests(unittest.TestCase):
    def test_all_api_modules_import(self) -> None:
        api_package = importlib.import_module("backend.app.api")
        failures: list[tuple[str, BaseException]] = []

        for module_info in pkgutil.walk_packages(
            api_package.__path__,
            f"{api_package.__name__}.",
        ):
            try:
                importlib.import_module(module_info.name)
            except BaseException as exc:  # pragma: no cover - reported by assertion below
                failures.append((module_info.name, exc))

        if failures:
            details = "\n".join(f"{name}: {exc!r}" for name, exc in failures)
            self.fail(f"API module imports failed:\n{details}")

    def test_application_router_imports_and_registers_routes(self) -> None:
        main = importlib.import_module("backend.app.main")
        app = main.create_app()
        paths = {route.path for route in app.routes}

        self.assertIn("/health", paths)
        self.assertGreater(len(paths), 1)


if __name__ == "__main__":
    unittest.main()
