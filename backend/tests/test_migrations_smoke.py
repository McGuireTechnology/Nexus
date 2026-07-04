from pathlib import Path
import unittest

from alembic.config import Config
from alembic.script import ScriptDirectory


REPO_ROOT = Path(__file__).resolve().parents[2]


class MigrationSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = Config(str(REPO_ROOT / "alembic.ini"))
        cls.script = ScriptDirectory.from_config(cls.config)

    def test_migration_graph_has_single_head(self) -> None:
        heads = self.script.get_heads()

        self.assertEqual(
            1,
            len(heads),
            f"Expected one Alembic head, found {heads}",
        )
        self.assertEqual(heads[0], self.script.get_current_head())

    def test_revision_modules_load_with_upgrade_functions(self) -> None:
        revisions = list(self.script.walk_revisions())

        self.assertGreater(len(revisions), 0)
        for revision in revisions:
            module = revision.module
            self.assertTrue(
                callable(getattr(module, "upgrade", None)),
                f"{revision.path} is missing upgrade()",
            )

    def test_revision_files_are_all_in_alembic_graph(self) -> None:
        version_dir = REPO_ROOT / "alembic" / "versions"
        revision_files = {
            path.resolve()
            for path in version_dir.glob("*.py")
            if path.name != "__init__.py"
        }
        graph_files = {Path(revision.path).resolve() for revision in self.script.walk_revisions()}

        self.assertSetEqual(revision_files, graph_files)


if __name__ == "__main__":
    unittest.main()
