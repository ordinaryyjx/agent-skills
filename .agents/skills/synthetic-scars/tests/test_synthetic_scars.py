"""synthetic-scars v2.0 单文件纯净架构与跨环境兼容性单元测试。"""

import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SKILL_MD = SKILL_ROOT / "SKILL.md"


class TestSyntheticScarsV2(unittest.TestCase):
    """验证 synthetic-scars v2.0 的纯净结构、无本地硬编码路径及核心生命周期规则。"""

    def test_minimal_portable_directory_structure(self):
        """Case 1: 验证已清理冗余 scripts/、references/、examples/ 与嵌套 skills/"""
        self.assertTrue(SKILL_MD.exists(), "SKILL.md 必须存在")
        for obsolete in ["scripts", "references", "examples", "skills", "plugin.json"]:
            self.assertFalse((SKILL_ROOT / obsolete).exists(), f"不应保留冗余项: {obsolete}")

    def test_no_hardcoded_local_paths_or_ceremonial_gates(self):
        """Case 2: 验证 SKILL.md 不包含本地绝对路径硬编码（可安全上传 GitHub）及旧 Flores 状态机"""
        content = SKILL_MD.read_text(encoding="utf-8")
        self.assertNotIn("D:\\", content, "严禁硬编码本地磁盘路径")
        self.assertNotIn("d:\\", content, "严禁硬编码本地磁盘路径")
        self.assertNotIn("?Promise", content, "不应残留旧版 Flores 状态机硬门禁")
        self.assertNotIn("1. The Pain", content, "不应强制绑定英文八股标题")

    def test_core_rules_and_lifecycle_mechanisms(self):
        """Case 3: 验证包含知识点分界、深度脱敏、同题合并、按需过滤与过时核验联动"""
        content = SKILL_MD.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---"))
        parts = content.split("---", 2)
        self.assertGreaterEqual(len(parts), 3)
        self.assertIn("name: synthetic-scars", parts[1])
        self.assertIn("description:", parts[1])

        for required in [
            "区分“普通知识点”与“伤疤”",
            "去己方隐私机密，留公开避雷对象",
            "同题合并与以新替旧",
            "context",
            "不人为设上限截断",
            "过时质疑",
            "output-director",
            "[待现场确认",
            "status: archived",
            ".agents/scars/",
        ]:
            self.assertIn(required, content, f"SKILL.md 缺失核心机制: {required}")


if __name__ == "__main__":
    unittest.main()
