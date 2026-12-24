"""Pins for the project contract: exit codes, validation messages, the survey's
guesses, through the public functions and commands."""
import argparse
import io
import json
import os
import unittest
from contextlib import redirect_stdout

from engine import branches as br, common as c, contract
from tests.test_core import Base, git_repo


def run(fn, **kw):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = fn(argparse.Namespace(**kw))
    return code, buf.getvalue()


class SchemaPins(unittest.TestCase):
    def test_type_is_checked_only_when_the_schema_names_one(self):
        self.assertEqual(contract.check_schema("x", {"type": "integer"}), ["manifest: expected integer"])
        self.assertEqual(contract.check_schema(True, {"type": "integer"}), ["manifest: expected integer"])
        self.assertEqual(contract.check_schema(3, {"type": "integer"}), [])
        self.assertEqual(contract.check_schema("anything", {}), [])
        self.assertEqual(contract.check_schema({"a": 1}, {"required": ["a"]}), [])
        self.assertEqual(contract.check_schema({}, {"required": ["a"]}), ["manifest: missing 'a'"])


class ContractPins(Base):
    def test_non_integer_contract_is_one_clear_error(self):
        p = self.project()
        m = c.load_manifest(p)
        m["contract"] = "1"
        c.write_json(p / ".brain" / "project.json", m)
        self.assertEqual(contract.validate(p), ["manifest: 'contract' must be an integer"])

    def test_validate_command_exit_codes(self):
        p = self.project()
        os.environ["BRAIN_PROJECT"] = str(p)
        code, out = run(contract.cmd_validate, project=str(p))
        self.assertEqual(code, 0)
        self.assertIn("valid", out)
        m = c.load_manifest(p)
        m["family"] = "cooking"
        c.write_json(p / ".brain" / "project.json", m)
        code, out = run(contract.cmd_validate, project=str(p))
        self.assertEqual(code, 1)
        self.assertIn("1 problem(s)", out)
        m["family"] = "software"
        m["contract"] = c.CONTRACT_VERSION + 1
        c.write_json(p / ".brain" / "project.json", m)
        code, out = run(contract.cmd_validate, project=str(p))
        self.assertEqual(code, 3)
        self.assertIn("stale brain", out)
        m["contract"] = 0
        c.write_json(p / ".brain" / "project.json", m)
        code, out = run(contract.cmd_validate, project=str(p))
        self.assertEqual(code, 1)
        self.assertIn("no schema file for contract v0", out)

    def test_validate_takes_the_folder_as_init_and_adopt_do(self):
        """`validate .` ended in a usage error, and gates written by hand were not looked at again."""
        p, other = self.project("one"), self.project("two")
        parser = argparse.ArgumentParser()
        contract.register(parser.add_subparsers())
        os.environ["BRAIN_PROJECT"] = str(other)

        def call(*words):
            buf, args = io.StringIO(), parser.parse_args(["validate", *words])
            with redirect_stdout(buf):
                return args.func(args), buf.getvalue()

        self.assertEqual(call(str(p)), (0, "one: contract v1 valid\n"))
        self.assertEqual(call("--project", str(p)), (0, "one: contract v1 valid\n"))
        self.assertEqual(call(), (0, "two: contract v1 valid\n"))
        before = os.getcwd()
        try:
            os.chdir(p)
            self.assertEqual(call("."), (0, "one: contract v1 valid\n"))
        finally:
            os.chdir(before)
        code, out = call(str(p / "nowhere"))
        self.assertEqual(code, 1)
        self.assertIn("not a folder", out)

    def test_init_command_exit_codes(self):
        d = git_repo(self.ws / "fresh")
        code, out = run(contract.cmd_init, path=str(d / "nope"), force=False, release=None, language=None, title=None, family="software")
        self.assertEqual(code, 1)
        self.assertIn("not a folder", out)
        (d / "a.txt").write_text("x")
        code, out = run(contract.cmd_init, path=str(d), force=False, release=None, language=None, title=None, family="software")
        self.assertEqual(code, 1)
        self.assertIn("use `brain adopt`", out)
        self.assertFalse((d / ".brain").exists())
        code, out = run(contract.cmd_init, path=str(d), force=True, release="pr", language=["de"], title="T", family="data")
        self.assertEqual(code, 0)
        self.assertIn(f"contract v{c.CONTRACT_VERSION} in fresh: created", out)
        m = c.load_manifest(d)
        self.assertEqual((m["release"]["rule"], m["languages"], m["family"]), ("pr", ["de"], "data"))
        # a fresh copy of the repository must know the project: what init made is committed, his file is not
        self.assertEqual(br.out(d, "status", "--porcelain"), "?? a.txt")
        self.assertIn(".brain/project.json", br.out(d, "ls-files").splitlines())
        # a second run changes nothing and says so
        code, out = run(contract.cmd_init, path=str(d), force=False, release=None, language=None, title=None, family="software")
        self.assertEqual(code, 0)
        self.assertIn("already complete, nothing changed", out)
        # a managed project whose manifest is wrong: init lists the problem and exits 1
        m["family"] = "cooking"
        c.write_json(d / ".brain" / "project.json", m)
        code, out = run(contract.cmd_init, path=str(d), force=False, release=None, language=None, title=None, family="software")
        self.assertEqual(code, 1)
        self.assertIn(" - ", out)
        self.assertIn("family", out)

    def test_adopt_command_exit_codes_and_survey(self):
        d = git_repo(self.ws / "old")
        (d / "app.py").write_text("x = 1\n")
        code, out = run(contract.cmd_adopt, path=str(d / "gone"), survey=False, title=None, family=None)
        self.assertEqual(code, 1)
        code, out = run(contract.cmd_adopt, path=str(d), survey=True, title=None, family=None)
        self.assertEqual(code, 0)
        self.assertIn("survey of old (nothing written)", out)
        self.assertFalse((d / ".brain").exists())
        code, out = run(contract.cmd_adopt, path=str(d), survey=False, title=None, family=None)
        self.assertEqual(code, 0, out)
        self.assertIn("adopted old: family software; added", out)
        self.assertIn("existing files untouched", out)
        self.assertEqual(br.out(d, "status", "--porcelain"), "?? app.py")
        self.assertIn(".brain/ext/README.md", br.out(d, "ls-files").splitlines())
        m = c.load_manifest(d)
        m["family"] = "cooking"
        c.write_json(d / ".brain" / "project.json", m)
        code, out = run(contract.cmd_adopt, path=str(d), survey=False, title=None, family=None)
        self.assertEqual(code, 1)
        self.assertIn(" - ", out)


class SurveyPins(Base):
    def test_python_project_with_tests_gets_a_test_command(self):
        d = git_repo(self.ws / "py")
        (d / "tests").mkdir()
        (d / "setup.py").write_text("")
        s = contract.survey(d)
        self.assertEqual(s["commands"]["check_full"], "python3 -m unittest discover -s tests -t .")
        (d / "pyproject.toml").write_text("[tool]\ndeps = ['pytest']\n")
        self.assertEqual(contract.survey(d)["commands"]["check_full"], "python3 -m pytest -q")
        (d / "pyproject.toml").write_text("[tool]\n")
        self.assertEqual(contract.survey(d)["commands"]["check_full"], "python3 -m unittest discover -s tests -t .")

    def test_a_package_json_test_script_is_not_replaced_by_the_python_guess(self):
        d = git_repo(self.ws / "mixed")
        (d / "tests").mkdir()
        (d / "setup.py").write_text("")
        (d / "package.json").write_text(json.dumps({"scripts": {"test": "jest"}}))
        s = contract.survey(d)
        self.assertEqual(s["commands"]["check_full"], "npm run test")
        self.assertEqual(s["types"], ["web-app", "python"])

    def test_makefile_test_target_and_yarn_pnpm(self):
        d = git_repo(self.ws / "mk")
        (d / "Makefile").write_text("test:\n\techo hi\n")
        self.assertEqual(contract.survey(d)["commands"]["check_full"], "make test")
        e = git_repo(self.ws / "yarn")
        (e / "package.json").write_text(json.dumps({"scripts": {"lint": "l", "typecheck": "t", "dev": "d"}}))
        (e / "yarn.lock").write_text("")
        s = contract.survey(e)
        self.assertEqual(s["commands"]["check_fast"], "yarn run lint && yarn run typecheck")
        self.assertEqual(s["commands"]["run"], "yarn run dev")
        self.assertEqual(s["commands"]["setup"], "yarn install")
        (e / "pnpm-lock.yaml").write_text("")
        self.assertEqual(contract.survey(e)["commands"]["setup"], "pnpm install")

    def test_counts_skip_git_and_node_modules_and_pick_the_family(self):
        d = self.ws / "plain"
        for rel in ("a.py", "b.TS", "n.md", "d.csv", ".git/x.py", "node_modules/y.js", "node_modules/z.md"):
            f = d / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("x")
        s = contract.survey(d)
        self.assertEqual(s["counts"], {"code": 2, "prose": 1, "data": 1})
        self.assertEqual(s["signals"], [])
        self.assertEqual(s["family"], "software")

    def test_family_from_the_mix_of_files(self):
        def mk(name, files):
            d = self.ws / name
            for rel in files:
                (d / rel).parent.mkdir(parents=True, exist_ok=True)
                (d / rel).write_text("x")
            return contract.survey(d)
        self.assertEqual(mk("code", ["a.py", "b.py", "n.md"])["family"], "software")
        self.assertEqual(mk("prose", ["n.md", "m.txt", "a.py"])["family"], "knowledge")
        self.assertEqual(mk("tie", ["n.md", "a.py"])["family"], "knowledge")
        self.assertEqual(mk("data", ["d.csv", "e.xlsx", "n.md", "a.py"])["family"], "data")
        self.assertEqual(mk("datatie", ["d.csv", "n.md"])["family"], "knowledge")
        self.assertEqual(mk("empty", ["Z.bin"])["family"], "knowledge")
        # every listed code, prose and data suffix counts once
        code = [f"f{i}{x}" for i, x in enumerate((".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs", ".swift", ".kt", ".java"))]
        prose = [f"p{i}{x}" for i, x in enumerate((".md", ".txt", ".docx", ".tex"))]
        data = [f"d{i}{x}" for i, x in enumerate((".csv", ".ipynb", ".parquet", ".xlsx"))]
        self.assertEqual(mk("all", code + prose + data)["counts"], {"code": 10, "prose": 4, "data": 4})

    def test_the_file_scan_stops_at_5000_files(self):
        d = self.ws / "big"
        d.mkdir()
        for i in range(5001):
            (d / f"f{i}.py").write_text("")
        self.assertEqual(contract.survey(d)["counts"]["code"], 5000)

    def test_vercel_json_is_noted_at_the_root_and_one_level_down(self):
        d = git_repo(self.ws / "v")
        (d / "web").mkdir()
        (d / "web" / "vercel.json").write_text("{}")
        self.assertTrue(any("vercel.json" in s for s in contract.survey(d)["signals"]))


if __name__ == "__main__":
    unittest.main()
