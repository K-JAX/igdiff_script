#!/usr/bin/env python3
import json, glob, os, sys
from pathlib import Path

def extract_usernames_from_items(items):
    """items is a list of objects that each have string_list_data"""
    users = set()
    for it in items:
        sld = it.get("string_list_data") or []
        for entry in sld:
            val = (entry.get("value") or "").strip()
            if val:
                users.add(val.lower())
    return users

def load_followers(folder: Path):
    """Followers live in followers_*.json (array root)."""
    followers = set()
    files = sorted(folder.glob("followers_*.json"))
    if not files:
        print("No followers_*.json found.", file=sys.stderr)
    for f in files:
        with open(f, "r", encoding="utf-8") as fh:
            try:
                data = json.load(fh)
            except json.JSONDecodeError as e:
                print(f"Could not parse {f}: {e}", file=sys.stderr)
                continue
            if isinstance(data, list):
                followers |= extract_usernames_from_items(data)
            else:
                print(f"Unexpected structure in {f} (expected list root).", file=sys.stderr)
    return followers

def load_following(folder: Path):
    """Following lives in following.json under relationships_following (list)."""
    following_file = folder / "following.json"
    following = set()
    if not following_file.exists():
        print("following.json not found.", file=sys.stderr)
        return following
    with open(following_file, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    items = data.get("relationships_following") or []
    if not isinstance(items, list):
        print("Unexpected structure in following.json (expected list at 'relationships_following').", file=sys.stderr)
        return following
    following |= extract_usernames_from_items(items)
    return following

def write_list(path: Path, rows):
    with open(path, "w", encoding="utf-8") as fh:
        for r in sorted(rows):
            fh.write(r + "\n")

def main():
    folder = Path(".")
    followers = load_followers(folder)
    following = load_following(folder)

    nonfollowers = following - followers        # you follow them; they don't follow you
    fans = followers - following                # they follow you; you don't follow them
    mutuals = followers & following

    # Write reports
    write_list(folder / "nonfollowers.txt", nonfollowers)
    write_list(folder / "fans.txt", fans)
    write_list(folder / "mutuals.txt", mutuals)

    # Console summary
    print(f"Following: {len(following)}")
    print(f"Followers: {len(followers)}")
    print(f"Mutuals:   {len(mutuals)}")
    print(f"Nonfollowers (you follow, not following back): {len(nonfollowers)}  -> nonfollowers.txt")
    print(f"Fans (follow you, you don't follow back):      {len(fans)}          -> fans.txt")

if __name__ == "__main__":
    main()

