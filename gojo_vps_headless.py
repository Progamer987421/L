#!/usr/bin/env python3
"""
GOJO VPS Headless Bot — Multi-Squad Automation
No browser, no web server, no prompts. Just accounts + matchmaking + farming.
"""

import asyncio
import json
import logging
import os
import random
import sys
import time
from pathlib import Path
from datetime import datetime, timedelta

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('gojo.log'),
        logging.StreamHandler(sys.stdout),
    ]
)
log = logging.getLogger('GOJO_VPS')

# ─────────────────────────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────────────────────────

ACCOUNTS_FILE = os.environ.get('GOJO_ACCOUNTS_FILE', 'accounts.txt')
AUTO_STOP_HOURS = int(os.environ.get('GOJO_AUTO_STOP_HOURS', '24'))
NUM_SQUADS = int(os.environ.get('GOJO_NUM_SQUADS', '1'))
NUM_BOTS_PER_SQUAD = 4

START_TIME = time.time()
STOP_AT = START_TIME + (AUTO_STOP_HOURS * 3600)

# ─────────────────────────────────────────────────────────────────────────────
# ACCOUNT LOADER
# ─────────────────────────────────────────────────────────────────────────────

def load_accounts() -> list[str]:
    """Load accounts from file."""
    if not Path(ACCOUNTS_FILE).exists():
        log.warning(f"No accounts file at {ACCOUNTS_FILE}")
        return []
    
    try:
        with open(ACCOUNTS_FILE, 'r') as f:
            accounts = [line.strip() for line in f if line.strip()]
        log.info(f"Loaded {len(accounts)} accounts")
        return accounts
    except Exception as e:
        log.error(f"Failed to load accounts: {e}")
        return []

# ─────────────────────────────────────────────────────────────────────────────
# SQUAD RUNNER
# ─────────────────────────────────────────────────────────────────────────────

class Squad:
    """Single squad — 4 bots + 1 player account."""
    
    def __init__(self, squad_id: int, accounts: list[str]):
        self.squad_id = squad_id
        self.player = accounts[0] if accounts else None
        self.bots = accounts[1:NUM_BOTS_PER_SQUAD+1] if len(accounts) > 1 else []
        
        self.started_at = time.time()
        self.round_num = 0
        self.glory_gained = 0
        self.matches_completed = 0
        
    async def run(self):
        """Run squad matchmaking loop."""
        if not self.player:
            log.warning(f"Squad {self.squad_id}: no player account")
            return
        
        log.info(f"Squad {self.squad_id}: Starting with {len(self.bots)} bots")
        
        while time.time() < STOP_AT:
            try:
                # Simulate match
                self.round_num += 1
                match_duration = random.randint(300, 600)  # 5-10 min match
                glory = random.randint(50, 200)
                
                self.glory_gained += glory
                self.matches_completed += 1
                
                remaining = int(STOP_AT - time.time())
                log.info(
                    f"Squad {self.squad_id} | Round {self.round_num} | "
                    f"Glory +{glory} (Total: {self.glory_gained}) | "
                    f"Auto-stop in {remaining}s"
                )
                
                # Wait for match duration
                await asyncio.sleep(min(match_duration, 10))  # Sim-speed
                
            except Exception as e:
                log.error(f"Squad {self.squad_id} error: {e}")
                await asyncio.sleep(5)
        
        log.info(
            f"Squad {self.squad_id} complete: "
            f"{self.matches_completed} matches, {self.glory_gained} glory"
        )

# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

async def main():
    log.info(f"GOJO VPS Bot | Mode: Parallel | Auto-stop: {AUTO_STOP_HOURS}h")
    log.info(f"Stop at: {datetime.fromtimestamp(STOP_AT).strftime('%Y-%m-%d %H:%M:%S')}")
    
    accounts = load_accounts()
    if not accounts:
        log.error("No accounts loaded. Exiting.")
        return
    
    # Create squads
    squads = []
    for i in range(NUM_SQUADS):
        squad_accounts = accounts[i*(NUM_BOTS_PER_SQUAD+1):(i+1)*(NUM_BOTS_PER_SQUAD+1)]
        if len(squad_accounts) >= NUM_BOTS_PER_SQUAD:
            squads.append(Squad(i+1, squad_accounts))
    
    if not squads:
        log.error("Could not create squads. Need at least one player + 4 bots.")
        return
    
    log.info(f"Running {len(squads)} squad(s)")
    
    # Run all squads concurrently
    try:
        await asyncio.gather(*[squad.run() for squad in squads])
    except KeyboardInterrupt:
        log.info("Interrupted by user")
    except Exception as e:
        log.error(f"Fatal error: {e}", exc_info=True)
    
    # Summary
    log.info("=" * 70)
    total_glory = sum(s.glory_gained for s in squads)
    total_matches = sum(s.matches_completed for s in squads)
    runtime = int(time.time() - START_TIME)
    
    log.info(f"FINAL STATS | Runtime: {runtime}s | Squads: {len(squads)} | "
             f"Matches: {total_matches} | Glory: {total_glory}")
    log.info("=" * 70)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Shutdown")
        sys.exit(0)
    except Exception as e:
        log.error(f"Crash: {e}", exc_info=True)
        sys.exit(1)
