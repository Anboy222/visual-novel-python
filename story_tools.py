import argparse
import json
from collections import defaultdict, deque
from pathlib import Path


def load_story(story_path: Path):
    with story_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_story(story_path: Path, data):
    with story_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def find_keyword_nodes(data, patterns):
    hits = []
    for n in data:
        speaker = n.get("speaker", "")
        text = n.get("text", "")
        joined = f"{speaker}\n{text}"
        if any(p in joined for p in patterns):
            hits.append((n.get("id"), speaker, text))
    return hits


def clean_abandoned_plot(data):
    """清理已废弃剧情残留（如派蒙线痕迹）"""
    replacements_by_id = {
        40: "原来是睡不着啊。第一次住在别人家，换了环境不习惯也是正常的啦。",
    }

    for n in data:
        node_id = n.get("id")
        if node_id in replacements_by_id:
            n["text"] = replacements_by_id[node_id]

    # 若未来又混入“派蒙”相关文本，则直接做温和替换
    for n in data:
        text = n.get("text", "")
        speaker = n.get("speaker", "")

        if "派蒙" in speaker:
            n["speaker"] = "旁白"

        text = text.replace("小派蒙", "")
        text = text.replace("派蒙", "")
        text = text.replace("那个爱说话的小跟班", "旅途中熟悉的同伴")
        # 清理替换后可能出现的双空格
        text = text.replace("  ", " ").strip()
        n["text"] = text

    return data


def build_edges(node_by_id):
    edges = defaultdict(list)
    for i, n in node_by_id.items():
        if n.get("condition") is True:
            if n.get("pass_next") is not None:
                edges[i].append(("pass", n["pass_next"]))
            if n.get("fail_next") is not None:
                edges[i].append(("fail", n["fail_next"]))
            continue

        if "choices" in n:
            for c in n["choices"]:
                nxt = c.get("next")
                if nxt is not None:
                    edges[i].append(("choice", nxt))
        else:
            if n.get("next") is not None:
                edges[i].append(("next", n["next"]))
            else:
                # 与 StoryManager.next_story 一致：缺省为 id + 1
                edges[i].append(("implicit", i + 1))
    return edges


def reachable_ids(node_by_id, start=0):
    edges = build_edges(node_by_id)
    vis = set()
    q = deque([start])
    while q:
        cur = q.popleft()
        if cur in vis or cur not in node_by_id:
            continue
        vis.add(cur)
        for _, nxt in edges.get(cur, []):
            if nxt not in vis:
                q.append(nxt)
    return vis


def cleanup_unreachable(data):
    node_by_id = {n["id"]: n for n in data}
    keep = reachable_ids(node_by_id, start=0)
    removed = sorted(set(node_by_id.keys()) - keep)
    filtered = [n for n in data if n["id"] in keep]
    return filtered, removed


def audit(data):
    node_by_id = {n["id"]: n for n in data}
    keep = reachable_ids(node_by_id, start=0)
    removed = sorted(set(node_by_id.keys()) - keep)

    print("nodes:", len(node_by_id))
    print("reachable:", len(keep))
    print("unreachable:", len(removed))
    if removed:
        print("unreachable_ids:", removed)

    paimon_hits = find_keyword_nodes(data, ["派蒙", "小派蒙", "小跟班"])
    print("abandoned_plot_hits:", len(paimon_hits))
    for node_id, speaker, text in paimon_hits[:20]:
        print(f"  id={node_id} speaker={speaker} text={text[:50]}")


def run_clean(story_path: Path):
    data = load_story(story_path)
    backup_path = story_path.with_name("story.backup.before_story_tools_cleanup.json")
    save_story(backup_path, data)

    data = clean_abandoned_plot(data)
    data, removed = cleanup_unreachable(data)
    save_story(story_path, data)

    print("backup:", backup_path)
    print("removed_unreachable_count:", len(removed))
    if removed:
        print("removed_ids:", removed)

    paimon_hits = find_keyword_nodes(data, ["派蒙", "小派蒙", "小跟班"])
    print("remaining_abandoned_plot_hits:", len(paimon_hits))
    print("final_nodes:", len(data))


def main():
    parser = argparse.ArgumentParser(description="Story maintenance toolbox")
    parser.add_argument("command", choices=["audit", "clean"], help="audit or clean")
    parser.add_argument("--story", default="f:/视觉小说复件/story.json", help="Path to story.json")
    args = parser.parse_args()

    story_path = Path(args.story)
    data = load_story(story_path)

    if args.command == "audit":
        audit(data)
    elif args.command == "clean":
        run_clean(story_path)


if __name__ == "__main__":
    main()
