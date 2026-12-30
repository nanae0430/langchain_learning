from pathlib import Path
import re

TASK_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")

WORKSPACE = Path(__file__).parent / "workspace"
WORKSPACE.mkdir(parents=True, exist_ok=True)


def _get_task_dir(task_id: str) -> Path:
    """获取并校验任务目录"""
    if not isinstance(task_id, str) or not TASK_ID_PATTERN.fullmatch(task_id):
        raise ValueError("Invalid task_id")
    return WORKSPACE / task_id


def _get_artifact_path(task_id: str, relative_path: str) -> Path:
    """获取并校验 Artifact 文件路径"""
    task_dir = _get_task_dir(task_id)
    artifact_dir = WORKSPACE / task_id / relative_path
    if not artifact_dir.resolve().is_relative_to(task_dir.resolve()):
        raise ValueError("Path traversal detected")
    return artifact_dir


def write_artifact(task_id: str, relative_path: str, content: str):
    artifact_dir = _get_artifact_path(task_id, relative_path)
    artifact_dir.parent.mkdir(parents=True, exist_ok=True)
    artifact_dir.write_text(content, encoding="utf-8")


def read_artifact(task_id: str, relative_path: str) -> str:
    artifact_dir = _get_artifact_path(task_id, relative_path)
    if not artifact_dir.exists() or not artifact_dir.is_file():
        raise ValueError("Invalid path")
    content = artifact_dir.read_text(encoding="utf-8")
    return content


def list_artifacts(task_id: str) -> list[str]:
    task_dir = _get_task_dir(task_id)
    return [
        str(path.relative_to(task_dir))
        for path in task_dir.rglob("*")
        if path.is_file()
    ]


if __name__ == "__main__":

    write_artifact("task_001", "analysis/paper.md", "论文分析结果")

    print(read_artifact("task_001", "analysis/paper.md"))
    print(list_artifacts("task_001"))

    try:
        read_artifact("task_002", "../task_001/analysis/paper.md")
    except ValueError as e:
        print(e)
