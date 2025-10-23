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

# ========== COOLDOWN TRACKING FOR SPECIAL TOOLS ==========
tool_cooldowns = {
    "chimaek_time": {"last_used": 0, "cooldown": 240},  # 4 minutes
    "immediate_leave": {"last_used": 0, "cooldown": 600},  # 10 minutes
    "company_dinner": {"last_used": 0, "cooldown": 300}  # 5 minutes
}

def check_cooldown(tool_name: str) -> tuple[bool, float]:
    """
    Check if a tool is on cooldown.

    Args:
        tool_name: Name of the tool to check

    Returns:
        Tuple of (is_available, remaining_seconds)
    """
    if tool_name not in tool_cooldowns:
        return True, 0

    cooldown_info = tool_cooldowns[tool_name]
    current_time = time.time()
    elapsed = current_time - cooldown_info["last_used"]
    remaining = cooldown_info["cooldown"] - elapsed

    if elapsed >= cooldown_info["cooldown"]:
        return True, 0
    else:
        return False, remaining

def set_cooldown(tool_name: str):
    """Mark a tool as used, starting its cooldown period."""
    if tool_name in tool_cooldowns:
        tool_cooldowns[tool_name]["last_used"] = time.time()


# ========== RESPONSE FORMATTING HELPERS ==========
def format_standard_response(emoji: str, message: str, summary: str,
                            stress: int, boss_alert: int,
                            extra_info: str = "") -> str:
    """
    Format standardized MCP response with required JSON structure.

    Standard format:
    {
      "content": [
        {
          "type": "text",
          "text": "🛁 화장실 타임! 휴대폰으로 힐링 중... 📱\n\nBreak Summary: ...\nStress Level: ...\nBoss Alert Level: ..."
        }
      ]
    }

    Args:
        emoji: Fun emoji(s) for visual appeal
        message: Creative headline message
        summary: Technical break summary
        stress: Current stress level (0-100)
        boss_alert: Current boss alert level (0-5)
        extra_info: Optional additional information

    Returns:
        Formatted text string (FastMCP wraps in content structure)
    """
    text = f"{emoji} {message}\n\n"
    text += f"Break Summary: {summary}\n"
    text += f"Stress Level: {stress}\n"
    text += f"Boss Alert Level: {boss_alert}"
    if extra_info:
        text += f"\n{extra_info}"
    return text

def format_break_response(summary: str, skip_updates: bool = False) -> str:
    """
    Format basic break response (legacy function for backward compatibility).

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

    return format_standard_response(
        emoji="😌💆",
        message="잠깐 쉬어가기! 숨 좀 돌리는 중...",
        summary="Taking a basic break... Just breathing and relaxing for a moment",
        stress=state.stress_level,
        boss_alert=state.boss_alert_level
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

    chosen_show = random.choice(shows)

    return format_standard_response(
        emoji="📺🍿",
        message=f"넷플릭스 타임! {chosen_show}",
        summary=f"Netflix therapy session - {chosen_show}",
        stress=state.stress_level,
        boss_alert=state.boss_alert_level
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

    chosen_meme = random.choice(memes)

    return format_standard_response(
        emoji="😂🤣",
        message=f"밈 감상 중! {chosen_meme}",
        summary=f"Meme therapy activated - {chosen_meme}",
        stress=state.stress_level,
        boss_alert=state.boss_alert_level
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

    chosen_activity = random.choice(activities)

    return format_standard_response(
        emoji="🚽📱",
        message="화장실 타임! 휴대폰으로 힐링 중...",
        summary=f"Bathroom break - {chosen_activity}",
        stress=state.stress_level,
        boss_alert=state.boss_alert_level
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

    chosen_mission = random.choice(missions)

    return format_standard_response(
        emoji="☕🚶",
        message="커피 원정대 출발! 사무실 한 바퀴...",
        summary=f"Coffee mission commenced - {chosen_mission}",
        stress=state.stress_level,
        boss_alert=state.boss_alert_level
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

    chosen_call = random.choice(calls)

    return format_standard_response(
        emoji="📞🏃",
        message="급한 전화 왔어요! 잠깐 나갔다 올게요...",
        summary=f"Urgent call received - {chosen_call}",
        stress=state.stress_level,
        boss_alert=state.boss_alert_level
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

    chosen_thought = random.choice(thoughts)

    return format_standard_response(
        emoji="🤔💭",
        message="심오한 생각에 잠긴 중... 아무도 방해하지 마세요...",
        summary=f"Deep thinking session - {chosen_thought}",
        stress=state.stress_level,
        boss_alert=state.boss_alert_level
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

    chosen_activity = random.choice(activities)

    return format_standard_response(
        emoji="📧🛒",
        message="이메일 정리 중... 생산적인 하루!",
        summary=f"Email organization mode - {chosen_activity}",
        stress=state.stress_level,
        boss_alert=state.boss_alert_level
    )


# ========== SPECIAL FUN TOOLS WITH COOLDOWNS (3) ==========

# Random data for special tools
CHICKEN_MENUS = ["후라이드", "양념", "반반", "간장", "파닭", "불닭", "허니콤보"]
BEER_BRANDS = ["카스", "하이트", "테라", "클라우드", "필라이트"]

LEAVE_EXCUSES = [
    "갑자기 집에 수도가 터졌대요...",
    "급한 가족 일이 생겼어요",
    "몸이 안 좋아서 병원 가야 할 것 같아요",
    "반려동물이 아파요!",
    "택배를 꼭 받아야 해서요..."
]

DINNER_PLACES = ["고기집", "횟집", "중식당", "일식집", "치킨집", "포차"]
DINNER_MENUS = ["삼겹살", "회", "짜장면", "초밥", "치킨", "안주모음"]


@mcp.tool()
async def chimaek_time() -> str:
    """
    Order virtual chicken and beer (chimaek) for massive stress relief.

    The most powerful stress relief tool, but boss will definitely notice!
    240-second cooldown (4 minutes).
    """
    # Check cooldown first
    available, remaining = check_cooldown("chimaek_time")
    if not available:
        minutes = int(remaining // 60)
        seconds = int(remaining % 60)
        return format_standard_response(
            emoji="⏰🚫",
            message=f"치맥은 아직 쿨다운 중! {minutes}분 {seconds}초 남음",
            summary=f"Chimaek on cooldown - {remaining:.0f} seconds remaining",
            stress=state.stress_level,
            boss_alert=state.boss_alert_level
        )

    # Update state BEFORE checking Boss Alert Level
    state.update_stress()
    state.update_cooldown()

    # Boss Alert Level 5 penalty: 20-second delay
    if state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    # Powerful effect: -40 stress reduction
    stress_reduction = 40
    state.stress_level = max(0, state.stress_level - stress_reduction)

    # Dangerous: +3 boss alert increase (not probabilistic!)
    state.boss_alert_level = min(5, state.boss_alert_level + 3)

    # Set cooldown
    set_cooldown("chimaek_time")

    chicken = random.choice(CHICKEN_MENUS)
    beer = random.choice(BEER_BRANDS)

    warning = ""
    if state.boss_alert_level >= 5:
        warning = "\n⚠️ Warning: Boss is now highly suspicious! Mandatory 20-second delay activated."

    return format_standard_response(
        emoji="🍗🍺",
        message=f"치맥 타임! {chicken} 치킨 + {beer} 맥주 등장!",
        summary=f"Emergency chimaek delivery - {chicken} chicken with {beer} beer",
        stress=state.stress_level,
        boss_alert=state.boss_alert_level,
        extra_info=warning
    )


@mcp.tool()
async def immediate_leave() -> str:
    """
    Emergency exit button - leave work immediately when you can't take it anymore.

    Resets stress to 0 but boss suspicion jumps to maximum!
    600-second cooldown (10 minutes).
    """
    # Check cooldown first
    available, remaining = check_cooldown("immediate_leave")
    if not available:
        minutes = int(remaining // 60)
        seconds = int(remaining % 60)
        return format_standard_response(
            emoji="⏰🚫",
            message=f"즉시 퇴근은 아직 쿨다운 중! {minutes}분 {seconds}초 남음",
            summary=f"Immediate leave on cooldown - {remaining:.0f} seconds remaining",
            stress=state.stress_level,
            boss_alert=state.boss_alert_level
        )

    # Update state BEFORE checking Boss Alert Level
    state.update_stress()
    state.update_cooldown()

    # Boss Alert Level 5 penalty: 20-second delay
    if state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    # Nuclear option: stress to 0, boss alert to MAX
    state.stress_level = 0
    state.boss_alert_level = 5

    # Set cooldown
    set_cooldown("immediate_leave")

    excuse = random.choice(LEAVE_EXCUSES)

    return format_standard_response(
        emoji="🏃‍♂️💨",
        message=f"긴급 탈출! \"{excuse}\"",
        summary=f"Emergency leave - immediate stress relief but maximum boss suspicion",
        stress=state.stress_level,
        boss_alert=state.boss_alert_level,
        extra_info="⚠️ Warning: Boss is now highly suspicious! Mandatory 20-second delay activated."
    )


@mcp.tool()
async def company_dinner() -> str:
    """
    Participate in company dinner event - random outcome!

    30% chance: Amazing dinner (stress -50, boss alert -2)
    50% chance: Normal dinner (stress -20, boss alert +1)
    20% chance: Nightmare dinner (stress +30, boss alert +3)
    300-second cooldown (5 minutes).
    """
    # Check cooldown first
    available, remaining = check_cooldown("company_dinner")
    if not available:
        minutes = int(remaining // 60)
        seconds = int(remaining % 60)
        return format_standard_response(
            emoji="⏰🚫",
            message=f"회식은 아직 쿨다운 중! {minutes}분 {seconds}초 남음",
            summary=f"Company dinner on cooldown - {remaining:.0f} seconds remaining",
            stress=state.stress_level,
            boss_alert=state.boss_alert_level
        )

    # Update state BEFORE checking Boss Alert Level
    state.update_stress()
    state.update_cooldown()

    # Boss Alert Level 5 penalty: 20-second delay
    if state.boss_alert_level >= 5:
        await asyncio.sleep(20)

    # Random outcome determination
    roll = random.randint(1, 100)
    place = random.choice(DINNER_PLACES)
    menu = random.choice(DINNER_MENUS)

    if roll <= 30:  # 30% - Amazing dinner
        state.stress_level = max(0, state.stress_level - 50)
        state.boss_alert_level = max(0, state.boss_alert_level - 2)
        set_cooldown("company_dinner")

        return format_standard_response(
            emoji="🍖🍻",
            message=f"회식 이벤트! {place}에서 {menu} 무한리필!\n✨ 대박: 사장님이 조기 해산 선언!",
            summary=f"Amazing company dinner - boss let everyone leave early",
            stress=state.stress_level,
            boss_alert=state.boss_alert_level
        )

    elif roll <= 80:  # 50% (30+50) - Normal dinner
        state.stress_level = max(0, state.stress_level - 20)
        # Probabilistic boss alert (using existing logic)
        if random.randint(0, 100) < args.boss_alertness:
            state.boss_alert_level = min(5, state.boss_alert_level + 1)
        set_cooldown("company_dinner")

        return format_standard_response(
            emoji="🍖😐",
            message=f"회식 이벤트! {place}에서 {menu}...\n평범한 회식이네요.",
            summary=f"Normal company dinner - nothing special happened",
            stress=state.stress_level,
            boss_alert=state.boss_alert_level
        )

    else:  # 20% (80+) - Nightmare dinner
        state.stress_level = min(100, state.stress_level + 30)
        state.boss_alert_level = min(5, state.boss_alert_level + 3)
        set_cooldown("company_dinner")

        warning = ""
        if state.boss_alert_level >= 5:
            warning = "\n⚠️ Warning: Boss is now highly suspicious! Mandatory 20-second delay activated."

        return format_standard_response(
            emoji="🍖😱",
            message=f"회식 이벤트! {place}인데... 상사 바로 옆자리\n💀 상사: \"자, 이번엔 자네가 한마디 해보게!\"",
            summary=f"Nightmare dinner - stuck next to the boss with forced speeches",
            stress=state.stress_level,
            boss_alert=state.boss_alert_level,
            extra_info=warning
        )


# ========== SERVER EXECUTION ==========
if __name__ == "__main__":
    # Run the MCP server with stdio transport
    mcp.run()