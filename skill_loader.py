from pathlib import Path
import yaml

SKILLS_DIR = Path(__file__).parent / "skills"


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


if __name__ == "__main__":
    print(list_skills())

    print(load_skill("paper-analysis"))
