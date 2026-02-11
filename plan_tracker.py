#!/usr/bin/env python3
"""Basit iş planlama ve ödeme takip uygulaması.

Özellikler:
- Kayıt ekleme (iş, ödeme, not)
- Tamamlandı olarak işaretleme
- Listeleme (tümü / açık / tamamlanan)
- Tarihe göre yaklaşan kayıtları görme

Veri dosyası: tasks.json (çalıştırılan dizinde)
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import List

DATA_FILE = Path("tasks.json")
DATE_FMT = "%Y-%m-%d"


@dataclass
class Item:
    id: int
    title: str
    kind: str
    due_date: str
    status: str = "open"
    created_at: str = ""
    note: str = ""


def _today_iso() -> str:
    return date.today().isoformat()


def load_items(path: Path | None = None) -> List[Item]:
    path = path or DATA_FILE
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [Item(**row) for row in raw]


def save_items(items: List[Item], path: Path | None = None) -> None:
    path = path or DATA_FILE
    path.write_text(
        json.dumps([asdict(i) for i in items], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def validate_date(value: str) -> str:
    datetime.strptime(value, DATE_FMT)
    return value


def next_id(items: List[Item]) -> int:
    return (max((item.id for item in items), default=0) + 1)


def add_item(title: str, kind: str, due_date: str, note: str = "") -> Item:
    items = load_items()
    item = Item(
        id=next_id(items),
        title=title,
        kind=kind,
        due_date=validate_date(due_date),
        created_at=_today_iso(),
        note=note.strip(),
    )
    items.append(item)
    save_items(items)
    return item


def complete_item(item_id: int) -> Item:
    items = load_items()
    for item in items:
        if item.id == item_id:
            item.status = "done"
            save_items(items)
            return item
    raise ValueError(f"Kayıt bulunamadı: {item_id}")


def filter_items(status: str = "all") -> List[Item]:
    items = load_items()
    if status == "all":
        return items
    return [i for i in items if i.status == status]


def upcoming_items(days: int = 7) -> List[Item]:
    items = load_items()
    start = date.today()
    end = start + timedelta(days=days)
    result: List[Item] = []
    for item in items:
        if item.status == "done":
            continue
        due = datetime.strptime(item.due_date, DATE_FMT).date()
        if start <= due <= end:
            result.append(item)
    return sorted(result, key=lambda i: i.due_date)


def format_item(item: Item) -> str:
    flag = "✅" if item.status == "done" else "🟡"
    note_part = f" | Not: {item.note}" if item.note else ""
    return f"{flag} #{item.id} [{item.kind}] {item.title} - {item.due_date}{note_part}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="İş planlama / ödeme takip CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    add_cmd = sub.add_parser("add", help="Yeni kayıt ekle")
    add_cmd.add_argument("title", help="Başlık")
    add_cmd.add_argument("--kind", choices=["is", "odeme", "not"], default="is")
    add_cmd.add_argument("--due", required=True, help="Son tarih (YYYY-MM-DD)")
    add_cmd.add_argument("--note", default="", help="Opsiyonel not")

    done_cmd = sub.add_parser("done", help="Kaydı tamamlandı yap")
    done_cmd.add_argument("id", type=int)

    list_cmd = sub.add_parser("list", help="Kayıtları listele")
    list_cmd.add_argument("--status", choices=["all", "open", "done"], default="all")

    up_cmd = sub.add_parser("upcoming", help="Yaklaşan kayıtları göster")
    up_cmd.add_argument("--days", type=int, default=7)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "add":
            item = add_item(args.title, args.kind, args.due, args.note)
            print("Eklendi:")
            print(format_item(item))
            return 0

        if args.command == "done":
            item = complete_item(args.id)
            print("Tamamlandı:")
            print(format_item(item))
            return 0

        if args.command == "list":
            items = filter_items(args.status)
            if not items:
                print("Kayıt yok.")
                return 0
            for item in sorted(items, key=lambda i: (i.status, i.due_date)):
                print(format_item(item))
            return 0

        if args.command == "upcoming":
            items = upcoming_items(args.days)
            if not items:
                print("Yaklaşan açık kayıt yok.")
                return 0
            for item in items:
                print(format_item(item))
            return 0

        parser.print_help()
        return 1
    except ValueError as exc:
        print(f"Hata: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
