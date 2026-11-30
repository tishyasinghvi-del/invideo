"""Run the agent from the command line on demo data.

    python -m tish.cli "linen shirt, slim shoulders, loose waist" --budget 80
    python -m tish.cli "linen shirt" --budget 80 --claude   # Claude writes the reply
"""

from __future__ import annotations

import argparse
import asyncio

from .demo import DemoSource
from .memory import MemoryStore
from .models import Constraints, ShoppingRequest
from .pipeline import run


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask the shopping agent.")
    parser.add_argument("request", help="what you want, or a product link")
    parser.add_argument("--budget", type=float)
    parser.add_argument("--must", action="append", default=[], help="a must-have (repeatable)")
    parser.add_argument("--claude", action="store_true", help="have Claude write the reply")
    args = parser.parse_args()

    is_link = args.request.startswith("http")
    request = ShoppingRequest(
        user_id="demo-user",
        text="" if is_link else args.request,
        links=[args.request] if is_link else [],
    )
    constraints = Constraints(budget=args.budget, must_have=args.must)
    verdict = asyncio.run(
        run(request, constraints, [DemoSource()], MemoryStore(), use_claude=args.claude)
    )
    print(verdict.message)


if __name__ == "__main__":
    main()
