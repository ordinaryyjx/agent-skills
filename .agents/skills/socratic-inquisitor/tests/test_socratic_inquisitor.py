"""socratic-inquisitor v2.0 单文件纯净架构单元测试套件。"""

import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SKILL_MD = SKILL_ROOT / "SKILL.md"


class TestSocraticInquisitorV2(unittest.TestCase):
    """验证 socratic-inquisitor v2.0 的极简结构与核心原则。"""

    def test_minimal_directory_structure(self):
        """Case 1: 验证已清理冗余 references/ 与 examples/，仅保留 SKILL.md 与 tests/"""
        self.assertTrue(SKILL_MD.exists(), "SKILL.md 必须存在")
        self.assertFalse((SKILL_ROOT / "references").exists(), "不应保留冗余 references/ 目录")
        self.assertFalse((SKILL_ROOT / "examples").exists(), "不应保留冗余 examples/ 目录")

    def test_skill_md_frontmatter_and_core_principles(self):
        """Case 2: 验证 SKILL.md 包含规范 Frontmatter、四大核心原则与退出机制"""
        content = SKILL_MD.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---"))
        parts = content.split("---", 2)
        self.assertGreaterEqual(len(parts), 3)
        fm = parts[1]
        self.assertIn("name: socratic-inquisitor", fm)
        self.assertIn("description:", fm)

        for required in [
            "只提问，不代写答案",
            "零赞美、零客套、去 AI 味",
            "问题必须带具体触发边界",
            "退出机制",
            "不套用固定花哨外壳和结尾台词",
            "核心脆弱假设",
            "关键反问",
        ]:
            self.assertIn(required, content, f"SKILL.md 缺失核心内容: {required}")


if __name__ == "__main__":
    unittest.main()
