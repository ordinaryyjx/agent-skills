"""prompt-architect v2.0 技能本地自检测试套件。
验证极简结构（SKILL.md + references/rubric_eval.md）、核心三大能力、自适应结构准则与 output-director 协同。
"""

import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
REFERENCES_DIR = SKILL_ROOT / "references"


class TestPromptArchitectV2(unittest.TestCase):
    """验证 prompt-architect v2.0 技能规范与结构完整性。"""

    def setUp(self):
        self.skill_md = SKILL_ROOT / "SKILL.md"
        self.rubric_md = REFERENCES_DIR / "rubric_eval.md"

    def test_streamlined_directory_structure(self):
        """Case 1: 验证已清理旧版 examples/、taxonomy.json 与 meta_patterns/，仅保留 rubric_eval.md"""
        self.assertTrue(self.skill_md.exists(), "SKILL.md 必须存在")
        self.assertTrue(self.rubric_md.exists(), "references/rubric_eval.md 必须存在")
        self.assertFalse((SKILL_ROOT / "examples").exists(), "不应保留冗余 examples/ 目录")
        self.assertFalse((REFERENCES_DIR / "taxonomy.json").exists(), "不应保留过时 taxonomy.json")
        self.assertFalse((REFERENCES_DIR / "quality_rubric.md").exists(), "不应保留旧版 quality_rubric.md")
        self.assertFalse((REFERENCES_DIR / "meta_patterns").exists(), "不应保留旧版 meta_patterns/ 目录")

    def test_skill_md_frontmatter_and_core_capabilities(self):
        """Case 2: 验证 SKILL.md 包含规范 Frontmatter、三大能力、轻量直给与去教条自适应结构"""
        content = self.skill_md.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---"))
        parts = content.split("---", 2)
        self.assertGreaterEqual(len(parts), 3)
        fm = parts[1]
        self.assertIn("name: prompt-architect", fm)
        self.assertIn("description:", fm)

        for required in [
            "日常 Prompt 编写/优化",
            "Agent System Prompt 设计",
            "范例逆向提炼",
            "轻量直给",
            "按场景自适应",
            "不硬中断",
            "{{变量名}}",
            "随任务复杂度调整",
            "约束松紧度",
            "运行期生效",
            "最小侵入原则",
            "references/rubric_eval.md",
            "output-director",
            "直接内联写入",
            "[待现场确认]",
        ]:
            self.assertIn(required, content, f"SKILL.md 缺失核心条款: {required}")

    def test_rubric_eval_reference(self):
        """Case 3: 验证按需参考文件 rubric_eval.md 包含 1-10 评分维度与致命缺陷扣分项"""
        content = self.rubric_md.read_text(encoding="utf-8")
        self.assertIn("1-10 分制", content)
        self.assertIn("致命缺陷硬扣分项", content)
        self.assertIn("output-director", content)


if __name__ == "__main__":
    unittest.main()
