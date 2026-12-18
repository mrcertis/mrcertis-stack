import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("installer", ROOT / "scripts/install_config.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)
plugins_spec = importlib.util.spec_from_file_location("install_plugins", ROOT / "scripts/install_plugins.py")
install_plugins = importlib.util.module_from_spec(plugins_spec)
plugins_spec.loader.exec_module(install_plugins)
start_spec = importlib.util.spec_from_file_location("prepare", ROOT / "skills/stack-start/scripts/prepare_project.py")
prepare = importlib.util.module_from_spec(start_spec)
start_spec.loader.exec_module(prepare)


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="stack test ")
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name).resolve() / "codex home"
        self.home.mkdir()
        self.tools = Path(self.temp.name) / "Tools"

    def install(self, apply=True, claude_home=None, antigravity_home=None):
        installer.install(self.home, self.tools, apply=apply,
                          claude_home=claude_home, antigravity_home=antigravity_home)

    def test_replace_preserve_backup_idempotency_and_codex_agents(self):
        (self.home / "AGENTS.md").write_text("Old unique instruction")
        (self.home / "rules").mkdir()
        (self.home / "rules/delegation.md").write_text("Old rule")
        (self.home / "config.toml").write_text('model = "test"')
        (self.home / "PROJECTS.md").write_text("private registry")
        other = {"hooks": [{"type": "command", "command": "echo other"}]}
        (self.home / "hooks.json").write_text(json.dumps({"extra": True, "hooks": {"UserPromptSubmit": [other]}}))
        dry_buf = io.StringIO()
        with redirect_stdout(dry_buf):
            self.install(apply=False)
        dry_out = dry_buf.getvalue()
        self.assertEqual((self.home / "AGENTS.md").read_text(), "Old unique instruction")
        self.assertEqual((self.home / "rules/delegation.md").read_text(), "Old rule")
        self.assertFalse((self.home / "rules/host-codex.md").exists())
        for rule_name in installer.RULE_FILES:
            self.assertIn(f"DRY RUN: {self.home / 'rules' / rule_name}", dry_out)
        self.assertFalse((self.home / "stack-backups").exists())
        self.install()
        agents = (self.home / "AGENTS.md").read_text()
        self.assertNotIn("Old unique instruction", agents)
        self.assertNotIn("<TOOLS_ROOT>", agents)
        self.assertNotIn("~/.codex", agents)
        self.assertIn(str(self.tools), agents)
        self.assertIn(f"{self.home}/rules/delegation.md", agents)
        self.assertIn("Thin Orchestrator", agents)
        self.assertIn("Anti-Imitation Locks", agents)
        for rule_name in installer.RULE_FILES:
            rule_path = self.home / "rules" / rule_name
            self.assertTrue(rule_path.is_file())
            rule_text = rule_path.read_text(encoding="utf-8")
            self.assertNotIn("<TOOLS_ROOT>", rule_text)
            self.assertNotIn("~/.codex", rule_text)
        self.assertIn(f"{self.home}/rules/host-codex.md", (self.home / "rules/delegation.md").read_text(encoding="utf-8"))
        self.assertIn("gpt-6.3-astra", (self.home / "rules/host-codex.md").read_text(encoding="utf-8"))
        self.assertIn(str(self.tools), (self.home / "rules/workflows.md").read_text(encoding="utf-8"))
        self.assertIn("Graphify", (self.home / "rules/wiki-and-gsd-reference.md").read_text(encoding="utf-8"))
        for role in ("planner", "implementer", "scout", "reviewer"):
            self.assertTrue((self.home / f"agents/{role}.toml").is_file())
        self.assertEqual((self.home / "config.toml").read_text(), 'model = "test"')
        self.assertEqual((self.home / "PROJECTS.md").read_text(), "private registry")
        hooks = json.loads((self.home / "hooks.json").read_text())
        self.assertTrue(hooks["extra"])
        self.assertEqual(hooks["hooks"]["UserPromptSubmit"][0], other)
        self.assertEqual(len(hooks["hooks"]["UserPromptSubmit"]), 2)
        command = hooks["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        output = subprocess.run(command, shell=True, input='{"hook_event_name":"SessionStart"}',
                                text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(output.stdout)["hookSpecificOutput"]["hookEventName"], "SessionStart")
        self.assertTrue((self.home / "skills/stack-start/scripts/prepare_project.py").is_file())
        self.assertTrue((self.home / "skills/researcher/SKILL.md").is_file())
        self.install()
        self.assertEqual(hooks, json.loads((self.home / "hooks.json").read_text()))
        backups = list((self.home / "stack-backups").iterdir())
        self.assertEqual(len(backups), 1)
        self.assertEqual((backups[0] / "0-AGENTS.md").read_text(), "Old unique instruction")
        manifest = json.loads((backups[0] / "manifest.json").read_text(encoding="utf-8"))
        delegation_entries = [m for m in manifest if m["target"] == str(self.home / "rules/delegation.md")]
        self.assertEqual(len(delegation_entries), 1)
        self.assertTrue(delegation_entries[0]["existed"])
        self.assertEqual((backups[0] / delegation_entries[0]["backup"]).read_text(encoding="utf-8"), "Old rule")

    def test_claude_and_antigravity_install_with_researcher(self):
        claude = Path(self.temp.name).resolve() / "claude home"
        agy = Path(self.temp.name).resolve() / "gemini home"
        claude.mkdir()
        agy.mkdir()
        (claude / "CLAUDE.md").write_text("# My own rules\n")
        for _ in range(2):
            self.install(apply=True, claude_home=claude, antigravity_home=agy)
        text = (claude / "CLAUDE.md").read_text()
        self.assertTrue(text.startswith("# My own rules\n"))
        self.assertEqual(text.count(f"@{self.home}/AGENTS.md"), 1)
        self.assertTrue((claude / "skills/researcher/SKILL.md").is_file())
        for role in ("planner", "implementer", "scout", "reviewer"):
            self.assertTrue((claude / f"agents/{role}.md").is_file())
        plugin_dir = agy / "config/plugins/mrcertis-stack"
        self.assertTrue((plugin_dir / "skills/carbon-architect/SKILL.md").is_file())
        self.assertTrue((plugin_dir / "skills/researcher/SKILL.md").is_file())
        rules_01 = plugin_dir / "rules/01-agents.md"
        self.assertTrue(rules_01.is_file())
        self.assertLessEqual(len(rules_01.read_bytes()), 24_000)
        rules_01_text = rules_01.read_text(encoding="utf-8")
        rules_01_body = "\n".join(
            line for line in rules_01_text.splitlines()
            if not line.startswith("<!-- Auto-synced from ~/.codex/AGENTS.md")
        )
        self.assertIn(str(self.tools), rules_01_body)
        self.assertIn(f"{self.home}/rules/delegation.md", rules_01_body)
        self.assertNotIn("<TOOLS_ROOT>", rules_01_body)
        self.assertNotIn("~/.codex", rules_01_body)
        usage_proc = subprocess.run(
            [sys.executable, str(plugin_dir / "scripts/agy-usage-report.py"), "--selftest"],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("selftest: ok", usage_proc.stdout)

    def test_claude_fresh_install_substitutes_codex_home(self):
        claude = Path(self.temp.name).resolve() / "claude fresh"
        claude.mkdir()
        self.install(apply=True, claude_home=claude)
        claude_md = (claude / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertTrue(claude_md.startswith(f"@{self.home}/AGENTS.md\n"))
        self.assertNotIn("~/.codex", claude_md)
        self.assertIn(f"{self.home}/rules/", claude_md)
        self.install(apply=True, claude_home=claude)
        self.assertEqual(len(list((self.home / "stack-backups").iterdir())), 1)

    def test_invalid_manifest_leaves_agents_untouched(self):
        (self.home / "AGENTS.md").write_text("old")
        for text in ("invalid", "[]", '{"hooks": []}', '{"hooks":{"Stop":[{}]}}'):
            (self.home / "hooks.json").write_text(text)
            with self.assertRaises(ValueError):
                self.install()
            self.assertEqual((self.home / "AGENTS.md").read_text(), "old")

    def test_override_and_symlink_refused(self):
        override = self.home / "AGENTS.override.md"
        override.write_text("override")
        with self.assertRaises(ValueError):
            self.install()
        override.unlink()
        target = Path(self.temp.name) / "original"
        target.write_text("preserve")
        (self.home / "AGENTS.md").symlink_to(target)
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(target.read_text(), "preserve")

    def test_rules_non_dir_and_symlink_refused(self):
        rules_path = self.home / "rules"
        rules_path.write_text("not a dir", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(rules_path.read_text(encoding="utf-8"), "not a dir")
        self.assertFalse((self.home / "AGENTS.md").exists())
        rules_path.unlink()

        ext_dir = Path(self.temp.name).resolve() / "ext rules"
        ext_dir.mkdir()
        rules_path.symlink_to(ext_dir)
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(list(ext_dir.iterdir()), [])
        self.assertFalse((self.home / "AGENTS.md").exists())
        rules_path.unlink()

        rules_path.mkdir()
        rule_target = Path(self.temp.name).resolve() / "rule-original"
        rule_target.write_text("keep rule", encoding="utf-8")
        (rules_path / "delegation.md").symlink_to(rule_target)
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(rule_target.read_text(encoding="utf-8"), "keep rule")
        self.assertFalse((self.home / "AGENTS.md").exists())

    def test_hook_events_and_no_input_echo(self):
        for event in ("SessionStart", "UserPromptSubmit", "PostCompact", "Stop"):
            output = subprocess.run([sys.executable, str(ROOT / "hooks/stack-context.py")],
                                    input=json.dumps({"hook_event_name": event, "prompt": "PRIVATE_SENTINEL"}),
                                    capture_output=True, text=True, check=True).stdout
            self.assertNotIn("PRIVATE_SENTINEL", output)
            data = json.loads(output) if output else {}
            if event == "PostCompact":
                self.assertEqual(set(data), {"systemMessage"})
            elif event == "Stop":
                self.assertFalse(data)
            else:
                self.assertEqual(data["hookSpecificOutput"]["hookEventName"], event)

    def test_project_preparation_scaffolds_lean_skeleton_idempotently(self):
        proj = Path(self.temp.name).resolve() / "new-app"
        proj.mkdir()
        (proj / "AGENTS.md").write_text("Custom rules\n", encoding="utf-8")
        created = prepare.prepare(proj)
        self.assertEqual((proj / "AGENTS.md").read_text(encoding="utf-8"), "Custom rules\n")
        self.assertTrue((proj / "CURRENT-WORK.md").is_file())
        self.assertTrue((proj / "gate").is_file())
        self.assertIn(".claude/worktrees/", (proj / ".gitignore").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(created), 3)
        # Second run is a no-op
        self.assertEqual(prepare.prepare(proj), [])

    def test_plugins_manifest_and_dry_run_installer(self):
        manifest = install_plugins.load_manifest()
        core_ids = {e["id"] for e in manifest["core"]}
        opt_ids = {e["id"] for e in manifest["optional"]}
        self.assertTrue({"ponytail", "zaebal", "rtk", "graphify", "context7", "choirboy-prompt",
                         "crawl4ai", "exa", "rea", "craft-anything", "mattpocock-skills"}.issubset(core_ids))
        self.assertEqual(opt_ids, {"gsd-core", "refero", "sl-ui-library"})
        buf = io.StringIO()
        with patch.object(install_plugins.subprocess, "run") as mock_run, redirect_stdout(buf):
            rc = install_plugins.main([
                "--codex-home", str(self.home),
                "--tools-root", str(self.tools),
                "--only", "ponytail,craft-anything,mattpocock-skills",
            ])
        self.assertEqual(rc, 0)
        mock_run.assert_not_called()
        self.assertIn("DRY RUN", buf.getvalue())

    def test_mcp_backup_preserves_first_snapshot_and_sha256_fail_closed(self):
        cfg = Path(self.temp.name).resolve() / "mcp_config.json"
        initial = {"mcpServers": {"existing": {"url": "https://example.com"}}}
        cfg.write_text(json.dumps(initial, indent=2) + "\n", encoding="utf-8")
        backup_root = self.home / "stack-backups" / "plugins-test"

        install_plugins.merge_json_mcp(cfg, {"a": {"url": "https://a.example"}}, apply=True, backup_root=backup_root)
        install_plugins.merge_json_mcp(cfg, {"b": {"url": "https://b.example"}}, apply=True, backup_root=backup_root)

        updated = json.loads(cfg.read_text(encoding="utf-8"))
        self.assertEqual(set(updated["mcpServers"]), {"existing", "a", "b"})
        backup_files = list(backup_root.iterdir())
        self.assertEqual(len(backup_files), 1)
        self.assertEqual(json.loads(backup_files[0].read_text(encoding="utf-8")), initial)

        # Verify craft-anything fails closed on missing or mismatched SHA256
        bad_entry = {
            "repo": "https://example.com/repo",
            "assets": {
                "macos_universal": {"filename": "fake.zip", "url": "https://example.com/fake.zip", "sha256": "0" * 64},
                "linux_x86_64": {"filename": "fake.tar.gz", "url": "https://example.com/fake.tar.gz", "sha256": ""},
                "linux_aarch64": {"filename": "fake.tar.gz", "url": "https://example.com/fake.tar.gz", "sha256": ""},
            },
        }
        fake_home = Path(self.temp.name).resolve() / "fake-home"
        fake_home.mkdir()
        def fake_retrieve(_url, dst):
            Path(dst).write_bytes(b"tampered-payload")
        with patch.object(install_plugins.Path, "home", return_value=fake_home), \
             patch.object(install_plugins.platform, "system", return_value="Darwin"), \
             patch.object(install_plugins.urllib.request, "urlretrieve", side_effect=fake_retrieve):
            with self.assertRaises(RuntimeError) as ctx:
                install_plugins.install_craft_anything(bad_entry, apply=True)
            self.assertIn("SHA256 mismatch", str(ctx.exception))

    def test_antigravity_settings_preserves_existing_keys_and_sets_default_model(self):
        agy = Path(self.temp.name).resolve() / "gemini home"
        settings_path = agy / "antigravity-cli/settings.json"
        settings_path.parent.mkdir(parents=True)
        original = {"theme": "dark", "model": "Gemini 4 Carbon (High)", "nested": {"keep": True}}
        settings_path.write_text(json.dumps(original, indent=2) + "\n", encoding="utf-8")

        self.install(apply=True, antigravity_home=agy)
        updated = json.loads(settings_path.read_text(encoding="utf-8"))
        self.assertEqual(updated["model"], "Gemini 4 Neon (Medium)")
        self.assertEqual(updated["theme"], "dark")
        self.assertEqual(updated["nested"], {"keep": True})

        backups = list((self.home / "stack-backups").iterdir())
        self.assertEqual(len(backups), 1)
        manifest = json.loads((backups[0] / "manifest.json").read_text(encoding="utf-8"))
        settings_entries = [m for m in manifest if m["target"] == str(settings_path)]
        self.assertEqual(len(settings_entries), 1)
        self.assertTrue(settings_entries[0]["existed"])
        backed_up = json.loads((backups[0] / settings_entries[0]["backup"]).read_text(encoding="utf-8"))
        self.assertEqual(backed_up, original)

        # Idempotent on second run (no new backup)
        self.install(apply=True, antigravity_home=agy)
        self.assertEqual(len(list((self.home / "stack-backups").iterdir())), 1)

    def test_agy_usage_report_counts_swarm_members_child(self):
        usage_spec = importlib.util.spec_from_file_location("agy_usage", ROOT / "antigravity/scripts/agy-usage-report.py")
        usage = importlib.util.module_from_spec(usage_spec)
        usage_spec.loader.exec_module(usage)

        brain = Path(self.temp.name).resolve() / "brain"
        root_id = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
        worker_id = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"
        (brain / root_id / ".system_generated" / "logs").mkdir(parents=True)
        (brain / root_id / ".system_generated" / "swarm").mkdir(parents=True)
        (brain / worker_id / ".system_generated" / "logs").mkdir(parents=True)

        (brain / root_id / ".system_generated" / "logs" / "transcript.jsonl").write_text(
            json.dumps({
                "created_at": "2026-12-02T12:00:00Z",
                "model": "gemini-4-carbon-high",
                "input_tokens": 10_000,
                "output_tokens": 1_000,
                "cache_read_tokens": 5_000,
            }) + "\n",
            encoding="utf-8",
        )
        (brain / worker_id / ".system_generated" / "logs" / "transcript.jsonl").write_text(
            json.dumps({
                "created_at": "2026-12-02T12:00:10Z",
                "model": "gemini-4-neon-medium",
                "input_tokens": 20_000,
                "output_tokens": 2_000,
                "cache_read_tokens": 10_000,
            }) + "\n",
            encoding="utf-8",
        )
        (brain / root_id / ".system_generated" / "swarm" / "members.json").write_text(
            json.dumps({
                "members": {
                    "coordinator": {"conversation_id": root_id, "role": "coordinator"},
                    "neon-implementer": {"conversation_id": worker_id, "role": "worker"},
                }
            }),
            encoding="utf-8",
        )

        buf = io.StringIO()
        with patch.object(usage, "BRAIN_DIR", brain), redirect_stdout(buf):
            rc = usage.main([root_id])
        self.assertEqual(rc, 0)
        out = buf.getvalue()
        self.assertIn("Swarm: neon-implementer", out)
        self.assertIn("Рой / ревью и кодинг (Swarm)", out)
        self.assertIn("Gemini 4 Carbon", out)
        self.assertIn("Gemini 4 Neon", out)

    def test_agy_usage_report_counts_gemini_helium_pricing(self):
        usage_spec = importlib.util.spec_from_file_location("agy_usage_helium", ROOT / "antigravity/scripts/agy-usage-report.py")
        usage = importlib.util.module_from_spec(usage_spec)
        usage_spec.loader.exec_module(usage)

        self.assertEqual(usage.detect_family("gemini-helium-xhigh"), "helium")
        self.assertEqual(usage.MODEL_FAMILIES["helium"]["label"], "Gemini Helium")
        c_in, c_out, c_cache, total = usage.calc_turn_cost("helium", 1_000_000, 1_000_000, 1_000_000)
        self.assertAlmostEqual(c_in, 1.50)
        self.assertAlmostEqual(c_out, 7.50)
        self.assertAlmostEqual(c_cache, 0.075)
        self.assertAlmostEqual(total, 9.075)

        brain = Path(self.temp.name).resolve() / "brain-helium"
        root_id = "cccccccc-cccc-cccc-cccc-cccccccccccc"
        (brain / root_id / ".system_generated" / "logs").mkdir(parents=True)
        (brain / root_id / ".system_generated" / "logs" / "transcript.jsonl").write_text(
            json.dumps({
                "created_at": "2026-12-19T12:00:00Z",
                "model": "gemini-helium-xhigh",
                "input_tokens": 1_000_000,
                "output_tokens": 1_000_000,
                "cache_read_tokens": 1_000_000,
            }) + "\n",
            encoding="utf-8",
        )
        buf = io.StringIO()
        with patch.object(usage, "BRAIN_DIR", brain), redirect_stdout(buf):
            rc = usage.main([root_id])
        self.assertEqual(rc, 0)
        out = buf.getvalue()
        self.assertIn("Gemini Helium", out)
        self.assertIn("$1,50", out)
        self.assertIn("$7,50", out)
        self.assertIn("$0,075", out)
        # IEEE 754 float round-half-to-even in fmt_usd: 0.075 -> $0,07 and 9.075 -> $9,07
        self.assertIn("$0,07", out)
        self.assertIn("$9,07", out)

    def test_hooks_adapter_prints_empty_json_on_noop(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "antigravity/hooks-adapter.py"), "pre-invocation"],
            input=json.dumps({"conversationId": "empty-test", "lastUserInput": ""}),
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(json.loads(proc.stdout.strip()), {})


if __name__ == "__main__":
    unittest.main()
