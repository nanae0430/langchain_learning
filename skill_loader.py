from pathlib import Path
import yaml
from pydantic import BaseModel, Field
import json
from langchain_core.messages import SystemMessage, HumanMessage

SKILLS_DIR = Path(__file__).parent / "skills"


class SkillSelection(BaseModel):
    skill_name: str | None = Field(description="选择的Skill名称，无适用Skill时返回null")


def parse_skill(path: Path):
    content = path.read_text(encoding="utf-8")

    _, metadata, instructions = content.split("---", 2)

    return yaml.safe_load(metadata), instructions.strip()


def list_skills():
    skills = []

    for path in SKILLS_DIR.glob("*/SKILL.md"):
        metadata, _ = parse_skill(path)

        skills.append(
            {
                "name": metadata["name"],
                "description": metadata["description"],
            }
        )

    return skills


def load_skill(name: str):
    for path in SKILLS_DIR.glob("*/SKILL.md"):
        metadata, instructions = parse_skill(path)

        if metadata["name"] == name:
            return instructions

    raise ValueError(f"Unknown skill: {name}")


async def select_skill(model, query: str):
    skills = list_skills()

    selector = model.with_structured_output(SkillSelection, method="json_mode")

    response = await selector.ainvoke(
        [
            SystemMessage(content=f"""
根据用户任务选择最合适的Skill。

可用Skills：
{json.dumps(skills, ensure_ascii=False)}

如果没有合适的Skill，返回null。
不得选择列表中不存在的Skill。

输出JSON，遵循以下Schema：
{json.dumps(SkillSelection.model_json_schema(), ensure_ascii=False)}
"""),
            HumanMessage(content=query),
        ]
    )

    name = response.skill_name

    if name is not None:
        if name not in {skill["name"] for skill in skills}:
            raise ValueError(f"Unknown skill: {name}")

    return name


if __name__ == "__main__":
    print(list_skills())

    print(load_skill("paper-analysis"))
