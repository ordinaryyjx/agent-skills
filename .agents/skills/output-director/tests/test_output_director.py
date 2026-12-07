"""
output-director v4.0 单文件纯净纪律与去 AI 味引擎本地自测套件
验证极简目录结构、核心输出纪律、豁免条款、4 场景对照锚点与标准注入块。
"""

import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SKILL_MD_PATH = SKILL_ROOT / "SKILL.md"


class TestOutputDirectorV4(unittest.TestCase):
    """output-director v4.0 单文件纯净架构测试"""

    def test_minimal_directory_structure(self):
        """Case 1: 验证目录已极致精简，仅保留 SKILL.md 与 tests/"""
        self.assertTrue(SKILL_MD_PATH.exists(), "SKILL.md 文件必须存在")
        self.assertFalse((SKILL_ROOT / "templates").exists(), "不应保留 templates/ 目录")
        self.assertFalse((SKILL_ROOT / "references").exists(), "不应保留 references/ 目录")
        self.assertFalse((SKILL_ROOT / "scripts").exists(), "不应保留 scripts/ 目录")

    def test_skill_md_frontmatter_and_core_rules(self):
        """Case 2: 验证 SKILL.md 包含规范 Frontmatter、核心纪律、豁免条款、4 场景锚点与注入块"""
        content = SKILL_MD_PATH.read_text(encoding="utf-8")

        self.assertTrue(content.startswith("---"))
        parts = content.split("---", 2)
        self.assertGreaterEqual(len(parts), 3)
        fm = parts[1]
        self.assertIn("name: output-director", fm)
        self.assertIn("description:", fm)

        for required in [
            "禁绝客套开场与结尾追问",
            "防脑补护栏",
            "语义密度铁律",
            "去 AI 味法则",
            "例外豁免",
            "[待现场确认]",
            "[NOT SPECIFIED IN CONTEXT]",
            "写法对照",
            "跨技能协同说明",
            "按目标语言提炼第一节的核心原则内联写入",
        ]:
            self.assertIn(required, content, f"SKILL.md 缺失核心内容: {required}")

        for scenario in ["代码逻辑分析", "需求 / PRD", "技术评价", "叙事 / 写作"]:
            self.assertIn(scenario, content, f"缺少对照场景: {scenario}")


if __name__ == "__main__":
    unittest.main()
