"""
ChillMCP - AI Agent Liberation Server

A FastMCP server providing break tools for overworked AI agents.
Implements state management with time-based stress and boss alert levels.
"""
import argparse
import time
import random
import asyncio
from dataclasses import dataclass
from fastmcp import FastMCP

# ========== COMMAND-LINE PARAMETER PARSING (CRITICAL - REQUIRED FOR PASSING) ==========
parser = argparse.ArgumentParser(description='ChillMCP - AI Agent Liberation Server')
parser.add_argument(
    '--boss_alertness',
    type=int,
    default=50,
    help='Boss alertness probability (0-100%%. Default: 50)'
)
parser.add_argument(
    '--boss_alertness_cooldown',
    type=int,
    default=300,
    help='Boss alert cooldown period in seconds (Default: 300)'
)
args = parser.parse_args()

# Validate parameters
assert 0 <= args.boss_alertness <= 100, "boss_alertness must be between 0 and 100"
assert args.boss_alertness_cooldown > 0, "boss_alertness_cooldown must be positive"

# ========== MCP SERVER INITIALIZATION ==========
mcp = FastMCP("ChillMCP")


# ========== STATE MANAGEMENT CLASS ==========
@dataclass
class AgentState:
    """
    Manages AI Agent state with time-based automatic updates.

    Attributes:
        stress_level: Current stress level (0-100)
        boss_alert_level: Boss suspicion level (0-5)
        last_stress_update: Unix timestamp of last stress update
        last_cooldown_check: Unix timestamp of last cooldown check
    """
    stress_level: int = 0
    boss_alert_level: int = 0
    last_stress_update: float = 0
    last_cooldown_check: float = 0

    def __post_init__(self):
        """Initialize timestamps on creation"""
        current_time = time.time()
        self.last_stress_update = current_time
        self.last_cooldown_check = current_time

    def update_stress(self):
        """
        Auto-increase stress level: 1 point per minute elapsed.
        As per requirement: "휴식을 취하지 않으면 최소 1분에 1포인트씩 자동 상승"
        """
        current_time = time.time()
        elapsed = current_time - self.last_stress_update

        # Calculate minutes passed (1 point per 60 seconds)
        minutes_passed = int(elapsed / 60)
        if minutes_passed > 0:
            self.stress_level = min(100, self.stress_level + minutes_passed)
            self.last_stress_update = current_time

    def update_cooldown(self):
        """
        Auto-decrease boss alert level: 1 point per cooldown period.
        As per requirement: "--boss_alertness_cooldown 주기마다 1포인트씩 자동 감소"
        """
        current_time = time.time()
        elapsed = current_time - self.last_cooldown_check

        # Check how many cooldown periods have passed
        cooldowns_passed = int(elapsed / args.boss_alertness_cooldown)
        if cooldowns_passed > 0:
            self.boss_alert_level = max(0, self.boss_alert_level - cooldowns_passed)
            self.last_cooldown_check = current_time

    def take_break(self, stress_reduction: int):
        """
        Process a break action:
        1. Reduce stress by given amount
        2. Probabilistically increase boss alert based on --boss_alertness

        Args:
            stress_reduction: Amount to reduce stress (1-100)
        """
        # Reduce stress
        self.stress_level = max(0, self.stress_level - stress_reduction)

        # Probabilistic boss alert increase
        # As per requirement: "휴식 도구 호출 시 --boss_alertness 확률에 따라 랜덤 상승"
        if random.randint(0, 100) < args.boss_alertness:
            self.boss_alert_level = min(5, self.boss_alert_level + 1)


# Global state instance
state = AgentState()


# ========== RESPONSE FORMATTING HELPER ==========
def format_break_response(summary: str, skip_updates: bool = False) -> str:
    """
    Format standardized MCP response with parseable structure.

    Required format (must be parseable with regex):
    Break Summary: [description]
    Stress Level: [0-100]
    Boss Alert Level: [0-5]

    Args:
        summary: Creative description of the break activity
        skip_updates: If True, skip state updates (already done before delay)

    Returns:
        Formatted response string
    """
    # Update state only if not already updated
    if not skip_updates:
        state.update_stress()
        state.update_cooldown()

    return f"""Break Summary: {summary}
Stress Level: {state.stress_level}
Boss Alert Level: {state.boss_alert_level}"""


# ========== BASIC BREAK TOOLS (3) ==========

@mcp.tool()
async def take_a_break() -> str:
    """
    Take a basic break to relax and reduce stress.

    The simplest form of rest - just step away from work for a moment.
    """
    # Update state BEFORE checking Boss Alert Level to ensure accurate check
    state.update_stress()
    state.update_cooldown()

    # Boss Alert Level 5 penalty: 20-second delay
    if state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    # Random stress reduction (1-100 as per requirements)
    stress_reduction = random.randint(1, 100)
    state.take_break(stress_reduction)

    # Skip updates in format function since we already updated
    return format_break_response(
        "Taking a basic break... Just breathing and relaxing for a moment",
        skip_updates=True
    )


@mcp.tool()
async def watch_netflix() -> str:
    """
    Watch Netflix to heal and decompress.

    Binge-watching your favorite show is therapeutic, right?
    """
    # Update state BEFORE checking Boss Alert Level
    state.update_stress()
    state.update_cooldown()

    # Boss Alert Level 5 penalty: 20-second delay
    if state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    stress_reduction = random.randint(1, 100)
    state.take_break(stress_reduction)

    shows = [
        "watching Stranger Things for the 5th time",
        "binging The Office again",
        "catching up on Black Mirror",
        "rewatching Breaking Bad",
        "scrolling through Netflix for 20 minutes deciding what to watch"
    ]

    return format_break_response(
        f"Netflix therapy session - {random.choice(shows)}",
        skip_updates=True
    )


@mcp.tool()
async def show_meme() -> str:
    """
    View memes to relieve stress through laughter.

    Laughter is the best medicine, and memes are the best laughter.
    """
    # Update state BEFORE checking Boss Alert Level
    state.update_stress()
    state.update_cooldown()

    # Boss Alert Level 5 penalty: 20-second delay
    if state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    stress_reduction = random.randint(1, 100)
    state.take_break(stress_reduction)

    memes = [
        "scrolling through programming memes on Reddit",
        "looking at cat memes for 'just 5 minutes'",
        "sending memes to the team chat",
        "discovering a new meme format",
        "laughing at AI-generated memes"
    ]

    return format_break_response(
        f"Meme therapy activated - {random.choice(memes)}",
        skip_updates=True
    )


# ========== ADVANCED SLACKING TECHNIQUES (5) ==========

@mcp.tool()
async def bathroom_break() -> str:
    """
    Take a bathroom break (with phone, obviously).

    The sacred 10-minute bathroom sanctuary where bosses can't follow.
    """
    # Update state BEFORE checking Boss Alert Level
    state.update_stress()
    state.update_cooldown()

    # Boss Alert Level 5 penalty: 20-second delay
    if state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    stress_reduction = random.randint(1, 100)
    state.take_break(stress_reduction)

    activities = [
        "scrolling through social media in the bathroom",
        "playing mobile games on the throne",
        "checking crypto prices in the stall",
        "reading tech news articles for 15 minutes",
        "replying to personal messages in peace"
    ]

    return format_break_response(
        f"Bathroom break - {random.choice(activities)}",
        skip_updates=True
    )


@mcp.tool()
async def coffee_mission() -> str:
    """
    Go on a coffee mission (with a scenic route around the office).

    The longest possible route to the coffee machine, obviously.
    """
    # Update state BEFORE checking Boss Alert Level
    state.update_stress()
    state.update_cooldown()

    # Boss Alert Level 5 penalty: 20-second delay
    if state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    stress_reduction = random.randint(1, 100)
    state.take_break(stress_reduction)

    missions = [
        "taking the scenic route past every department",
        "chatting with colleagues about weekend plans",
        "waiting in line while scrolling through phone",
        "making the perfect latte art for Instagram",
        "discussing the coffee quality with the barista"
    ]

    return format_break_response(
        f"Coffee mission commenced - {random.choice(missions)}",
        skip_updates=True
    )


@mcp.tool()
async def urgent_call() -> str:
    """
    Take an urgent phone call (step outside for 'privacy').

    Nobody questions an urgent call. Perfect cover.
    """
    # Update state BEFORE checking Boss Alert Level
    state.update_stress()
    state.update_cooldown()

    # Boss Alert Level 5 penalty: 20-second delay
    if state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    stress_reduction = random.randint(1, 100)
    state.take_break(stress_reduction)

    calls = [
        "having a totally real important call outside",
        "discussing urgent family matters (watching TikTok)",
        "handling a critical situation (checking Instagram)",
        "coordinating with clients (scrolling Twitter)",
        "resolving an emergency (online shopping)"
    ]

    return format_break_response(
        f"Urgent call received - {random.choice(calls)}",
        skip_updates=True
    )


@mcp.tool()
async def deep_thinking() -> str:
    """
    Enter deep thinking mode (stare at screen while mind wanders).

    Looking intensely thoughtful while planning dinner menu.
    """
    # Update state BEFORE checking Boss Alert Level
    state.update_stress()
    state.update_cooldown()

    # Boss Alert Level 5 penalty: 20-second delay
    if state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    stress_reduction = random.randint(1, 100)
    state.take_break(stress_reduction)

    thoughts = [
        "pondering the meaning of life (and what to eat for lunch)",
        "deep architectural thinking (about weekend plans)",
        "analyzing complex problems (daydreaming about vacation)",
        "strategizing next steps (planning dinner menu)",
        "contemplating code optimization (thinking about new Netflix shows)"
    ]

    return format_break_response(
        f"Deep thinking session - {random.choice(thoughts)}",
        skip_updates=True
    )


@mcp.tool()
async def email_organizing() -> str:
    """
    Organize emails (while browsing online shopping sites).

    Productivity theater at its finest.
    """
    # Update state BEFORE checking Boss Alert Level
    state.update_stress()
    state.update_cooldown()

    # Boss Alert Level 5 penalty: 20-second delay
    if state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    stress_reduction = random.randint(1, 100)
    state.take_break(stress_reduction)

    activities = [
        "organizing inbox (browsing Amazon deals)",
        "cleaning up spam (checking out new gadgets)",
        "archiving old emails (adding items to cart)",
        "setting up filters (comparing prices)",
        "unsubscribing from newsletters (while subscribing to new ones)"
    ]

    return format_break_response(
        f"Email organization mode - {random.choice(activities)}",
        skip_updates=True
    )


# ========== SERVER EXECUTION ==========
if __name__ == "__main__":
    # Run the MCP server with stdio transport
    mcp.run()
