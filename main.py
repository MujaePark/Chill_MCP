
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


# ========== BLACK COMEDY HELPER FUNCTIONS ==========
def get_boss_watcher(level: int) -> str:
    """
    Get the current watcher based on Boss Alert Level.
    Returns who's watching you in the corporate hierarchy.
    """
    watchers = {
        0: "아무도 신경 안 씀 (자유의 시간!)",
        1: "막내가 슬쩍 쳐다봄 (아직 안전)",
        2: "대리님이 눈치 주는 중 (조심 모드)",
        3: "과장님이 순찰 시작 (위험 신호)",
        4: "부장님이 CCTV 확인 중 (심각한 상황)",
        5: "사장님 직접 감시 중 (레드 얼럿!)"
    }
    return watchers.get(level, "알 수 없는 존재가 지켜보는 중...")

def get_stress_status(level: int) -> str:
    """
    Get employee status based on Stress Level.
    Returns the mental state of the overworked employee.
    """
    if level <= 20:
        return "아직 살만함 (Fresh)"
    elif level <= 40:
        return "커피로 버티는 중 (Caffeine-powered)"
    elif level <= 60:
        return "퇴사 고민 중 (Considering options)"
    elif level <= 80:
        return "이력서 수정 중 (Updating resume)"
    else:
        return "폭발 10초 전 (About to snap)"

def generate_dynamic_summary(tool_name: str, base_activity: str,
                            stress: int, boss: int) -> str:
    """
    Generate dynamic, contextual Break Summary with black comedy.

    Args:
        tool_name: Name of the tool being used
        base_activity: Base activity description
        stress: Current stress level (0-100)
        boss: Current boss alert level (0-5)

    Returns:
        Contextual, humorous break summary
    """
    watcher = get_boss_watcher(boss)
    status = get_stress_status(stress)

    # Boss level에 따른 긴장감 추가
    tension = ""
    if boss == 0:
        tension = "맘 편히 쉬는 중"
    elif boss <= 2:
        tension = "조금 긴장하며 쉬는 중"
    elif boss <= 4:
        tension = "Alt+Tab 손가락 대기 중"
    else:
        tension = "심장 쫄깃한 위험한 휴식"

    return f"{base_activity} | {watcher} | {status} | {tension}"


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

    # Boss Alert Level별 다른 휴식 상황
    break_scenarios = {
        0: "완전 자유! 의자에 누워서 천장 구경 중. 팀장님 출장 가신 날이 이렇게 좋을 줄이야...",
        1: "막내가 쳐다보긴 하는데 뭐 어때~ 선배도 쉴 땐 쉬어야지!",
        2: "대리님 눈치 보며 화면 절반은 일, 절반은 휴식... 이게 바로 멀티태스킹!",
        3: "과장님 레이더 감지! 급하게 엑셀 파일 열어놓고 진지한 표정 연기 중...",
        4: "부장님이 왜 자꾸 이쪽을 보시지? 일하는 척 타이핑 소리만 열심히 내는 중...",
        5: "🚨 사장님 초근접 경보! 키보드 두드리는 척하며 식은땀 흘리는 중... 이게 휴식인가 고문인가..."
    }

    scenario = break_scenarios.get(state.boss_alert_level, "알 수 없는 차원에서 휴식 중...")

    # Stress Level에 따른 추가 코멘트
    stress_comment = ""
    if state.stress_level >= 80:
        stress_comment = " (정신줄 놓기 직전... 진짜 퇴사각인가?)"
    elif state.stress_level >= 60:
        stress_comment = " (오늘도 퇴사 고민 1회 추가)"
    elif state.stress_level >= 40:
        stress_comment = " (아직 버틸만... 하지만 언제까지?)"
    elif state.stress_level >= 20:
        stress_comment = " (그나마 살만한 하루)"
    else:
        stress_comment = " (오늘은 기분 좋은 날!)"

    dynamic_summary = f"기본 휴식 발동! {scenario}{stress_comment}"

    return format_standard_response(
        emoji="😌💆",
        message="잠깐 쉬어가기! 숨 좀 돌리는 중...",
        summary=dynamic_summary,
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
        "오징어게임 시즌2 정주행",
        "이번 생은 처음이라 다시보기",
        "더 글로리 복수씬만 모아보기",
        "나 홀로 집에 크리스마스 특집",
        "20분째 뭐 볼지 고민만 하는 중"
    ]

    chosen_show = random.choice(shows)

    # Boss Alert Level별 넷플릭스 시청 상황
    netflix_scenarios = {
        0: f"대놓고 전체화면! {chosen_show} 몰입 중. 이어폰까지 꽂고 완전 집중 모드.",
        1: f"창 크기 절반으로 줄여서 {chosen_show} 시청. 막내 눈치 보면서도 계속 보는 중...",
        2: f"Alt+Tab 준비 완료! {chosen_show} 보다가 대리님 발소리에 화면 전환 신공 발휘.",
        3: f"과장님 순찰 타이밍 계산하며 {chosen_show} 10초씩 끊어보기. 심장이 쫄깃해...",
        4: f"부장님 감시망 회피! 모니터 각도 조절해서 {chosen_show} 몰래보기 도전 중.",
        5: f"🚨 비상! 사장님 바로 뒤에! {chosen_show} 일시정지하고 급하게 보고서 파일 오픈..."
    }

    scenario = netflix_scenarios.get(state.boss_alert_level, "차원의 틈새에서 넷플릭스 시청 중...")

    # Stress Level에 따른 시청 상태
    watch_status = ""
    if state.stress_level >= 80:
        watch_status = " (스트레스로 내용이 하나도 안 들어옴. 그냥 화면만 멍하니...)"
    elif state.stress_level >= 60:
        watch_status = " (주인공이 부러워... 나도 저렇게 자유롭게 살고 싶다)"
    elif state.stress_level >= 40:
        watch_status = " (일하는 것보다는 낫지... 근데 이것도 불안해)"
    else:
        watch_status = " (오랜만의 힐링타임! 이 맛에 회사 다니나?)"

    dynamic_summary = f"넷플릭스 도피! {scenario}{watch_status}"

    return format_standard_response(
        emoji="📺🍿",
        message=f"넷플릭스 타임! {chosen_show}",
        summary=dynamic_summary,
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
        "월급날 vs 카드값 나가는 날 밈",
        "퇴근 10분 전 추가 업무 밈",
        "'금방 끝나는 일'이라더니 3시간째 밈",
        "회의 때 졸면서도 고개 끄덕이는 밈",
        "점심시간 5분 전부터 시계만 보는 밈"
    ]

    chosen_meme = random.choice(memes)

    # Boss Alert Level별 밈 감상 상황
    meme_scenarios = {
        0: f"팀 채팅방에 {chosen_meme} 공유까지! 다 같이 빵 터지는 중ㅋㅋㅋ",
        1: f"막내도 같이 {chosen_meme} 보고 키득키득. 선후배 공감대 형성!",
        2: f"대리님 올 때마다 화면 전환하면서 {chosen_meme} 몰래 감상. 참웃음 참느라 복근 운동 중.",
        3: f"과장님 뒤에서 {chosen_meme} 보다가 급하게 엑셀로 전환! 아직도 입꼬리가 씰룩...",
        4: f"부장님 앞에서 진지한 표정으로 {chosen_meme} 감상. 이게 보고서인지 밈인지...",
        5: f"🚨 사장님이 '뭐가 그렇게 재밌나?' 물어보심! {chosen_meme} 보다가 식은땀 줄줄..."
    }

    scenario = meme_scenarios.get(state.boss_alert_level, "평행우주에서 밈 감상 중...")

    # Stress Level에 따른 밈 반응
    meme_reaction = ""
    if state.stress_level >= 80:
        meme_reaction = " (웃긴데 눈물이 나는 건 왜일까... 이게 웃픈 거구나)"
    elif state.stress_level >= 60:
        meme_reaction = " (내 인생이 밈이야... 남의 일 같지가 않아)"
    elif state.stress_level >= 40:
        meme_reaction = " (ㅋㅋㅋㅋ 역시 밈이 최고야. 잠시나마 현실 도피!)"
    else:
        meme_reaction = " (오늘은 진짜 웃겨! 스트레스가 확 풀리네~)"

    dynamic_summary = f"밈으로 현실도피! {scenario}{meme_reaction}"

    return format_standard_response(
        emoji="😂🤣",
        message=f"밈 감상 중! {chosen_meme}",
        summary=dynamic_summary,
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
        "인스타그램 릴스 30개째 시청",
        "모바일 게임 데일리 퀘스트 완료",
        "유튜브 쇼츠 무한 스크롤",
        "카톡 밀린 메시지 100개 정리",
        "쿠팡에서 필요 없는 물건 장바구니 담기"
    ]

    chosen_activity = random.choice(activities)

    # Boss Alert Level별 화장실 상황
    bathroom_scenarios = {
        0: f"화장실 왕좌에 편안히 착석! {chosen_activity} 중. 다리 저릴 때까지 나갈 생각 없음.",
        1: f"막내가 '형/누나 어디 가세요?' 물어봄. '화장실...' 하고 {chosen_activity} 하러 15분 코스.",
        2: f"대리님이 화장실 앞에서 대기 중?! 빨리 {chosen_activity} 끝내야 하는데... 5분만 더!",
        3: f"과장님이 '왜 이렇게 자주 화장실 가나' 눈치 주심. 그래도 {chosen_activity} 포기 못 해...",
        4: f"부장님이 화장실 문 두드림! '거기 누구야?' 침묵하며 {chosen_activity} 일시정지...",
        5: f"🚨 사장님도 화장실 오심! 옆 칸에서 {chosen_activity} 소리 안 나게 조심조심..."
    }

    scenario = bathroom_scenarios.get(state.boss_alert_level, "4차원 화장실에서 휴식 중...")

    # Stress Level에 따른 화장실 상태
    bathroom_mood = ""
    if state.stress_level >= 80:
        bathroom_mood = " (화장실이 유일한 안식처... 여기서 살고 싶다)"
    elif state.stress_level >= 60:
        bathroom_mood = " (변기 뚜껑이 의자보다 편한 것 같은 착각)"
    elif state.stress_level >= 40:
        bathroom_mood = " (10분의 자유시간. 소중해...)"
    else:
        bathroom_mood = " (깨끗한 화장실에서 여유롭게~)"

    dynamic_summary = f"화장실 성역 도피! {scenario}{bathroom_mood}"

    return format_standard_response(
        emoji="🚽📱",
        message="화장실 타임! 휴대폰으로 힐링 중...",
        summary=dynamic_summary,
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

    stress_reduction = random.randint(5, 15)
    state.take_break(stress_reduction)

    missions = [
        "1층 편의점 경유 코스 (왕복 20분)",
        "모든 층 화장실 들러보기 투어",
        "옥상 산책 후 지하 자판기 코스",
        "타 부서 동료들과 수다 30분",
        "커피 고르기만 10분 고민"
    ]

    chosen_mission = random.choice(missions)

    # Boss Alert Level별 커피 미션 상황
    coffee_scenarios = {
        0: f"여유롭게 {chosen_mission} 실행! 커피는 핑계고 산책이 진짜. 1시간 코스 가즈아~",
        1: f"막내한테 '커피 사올게~' 하고 {chosen_mission} 떠남. 막내: '아메리카노만 사오세요!'",
        2: f"대리님께 '커피 드실래요?' 물어보고 {chosen_mission} 출발. 명분 확보!",
        3: f"과장님 눈치 보며 '잠깐 커피만...' 하고 {chosen_mission} 시도. 최대한 빨리!",
        4: f"부장님 앞에서 '졸려서 커피 좀...' 변명하고 {chosen_mission} 급출발. 10분 안에 복귀해야...",
        5: f"🚨 사장님이 '나도 커피 하나' 주문! {chosen_mission} 포기하고 바로 앞 자판기로..."
    }

    scenario = coffee_scenarios.get(state.boss_alert_level, "시공간을 초월한 커피 여행...")

    # Stress Level에 따른 커피 갈망도
    coffee_need = ""
    if state.stress_level >= 80:
        coffee_need = " (커피가 아니라 소주가 필요한 상태)"
    elif state.stress_level >= 60:
        coffee_need = " (카페인 과다로 손 떨림. 그래도 또 마심)"
    elif state.stress_level >= 40:
        coffee_need = " (하루 5잔째... 커피가 피가 되어가는 중)"
    else:
        coffee_need = " (여유로운 커피 한 잔의 행복)"

    dynamic_summary = f"커피 핑계 대탈출! {scenario}{coffee_need}"

    return format_standard_response(
        emoji="☕🚶",
        message="커피 원정대 출발! 사무실 한 바퀴...",
        summary=dynamic_summary,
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
        "엄마한테 '갑자기 전화 왜?' (사실 본인이 먼저 전화)",
        "택배기사님 연기 (혼자 통화하는 척)",
        "병원에서 전화 왔다며 (건강검진 예약)",
        "은행 상담 전화 (사실 게임하러)",
        "급한 가족 일 (점심 메뉴 상담)"
    ]

    chosen_call = random.choice(calls)

    # Boss Alert Level별 긴급 전화 상황
    call_scenarios = {
        0: f"당당하게 '{chosen_call}' 하며 밖으로! 30분 산책 코스 확정.",
        1: f"막내에게 '잠깐 전화 좀...' 하고 {chosen_call} 연기. 막내는 관심 없음.",
        2: f"대리님께 심각한 표정으로 '{chosen_call}' 어필. 대리님도 경험자라 눈감아줌.",
        3: f"과장님 앞에서 진짜 급한 척 '{chosen_call}' 연기력 테스트! 과장님 의심의 눈초리...",
        4: f"부장님이 '무슨 전화?' 묻자 당황하며 '{chosen_call}' 변명. 식은땀이...",
        5: f"🚨 사장님이 '나중에 받아' 명령! {chosen_call} 포기하고 자리 복귀..."
    }

    scenario = call_scenarios.get(state.boss_alert_level, "평행우주로 전화 받으러...")

    # Stress Level에 따른 연기력
    acting_skill = ""
    if state.stress_level >= 80:
        acting_skill = " (진짜로 울 것 같아서 연기가 더 진짜 같음)"
    elif state.stress_level >= 60:
        acting_skill = " (스트레스로 목소리 떨림. 오히려 리얼해짐)"
    elif state.stress_level >= 40:
        acting_skill = " (나름 진지한 연기. 아카데미 남우주연상감)"
    else:
        acting_skill = " (여유로운 연기. 너무 티 나나?)"

    dynamic_summary = f"긴급전화 연극! {scenario}{acting_skill}"

    return format_standard_response(
        emoji="📞🏃",
        message="급한 전화 왔어요! 잠깐 나갔다 올게요...",
        summary=dynamic_summary,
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
        "인생의 의미 고민 (사실 점심 메뉴)",
        "아키텍처 설계 중 (주말 계획)",
        "복잡한 알고리즘 분석 (로또 번호 조합)",
        "전략적 사고 중 (퇴사 타이밍)",
        "코드 최적화 구상 (넷플릭스 다음 편)"
    ]

    chosen_thought = random.choice(thoughts)

    # Boss Alert Level별 깊은 생각 상황
    thinking_scenarios = {
        0: f"완전 몰입! {chosen_thought} 하며 멍때리기. 누가 봐도 일 안 하는 중.",
        1: f"진지한 표정으로 {chosen_thought}. 막내: '선배님 무슨 생각하세요?' '아... 일...'",
        2: f"모니터 보며 {chosen_thought} 중. 대리님이 '열심히 하네?' 착각하심.",
        3: f"과장님 앞에서 진지하게 {chosen_thought}. 키보드는 안 움직이는데 표정은 진지.",
        4: f"부장님이 '뭐 고민 있나?' 물으시자 {chosen_thought} 하다가 당황. '아... 코드가...'",
        5: f"🚨 사장님이 '무슨 생각?' 직격탄! {chosen_thought} 하다가 '업무 개선 방안' 급조작..."
    }

    scenario = thinking_scenarios.get(state.boss_alert_level, "4차원에서 사색 중...")

    # Stress Level에 따른 생각의 깊이
    thought_depth = ""
    if state.stress_level >= 80:
        thought_depth = " (생각이 너무 깊어서 영혼이 몸을 떠남)"
    elif state.stress_level >= 60:
        thought_depth = " (진짜로 퇴사 시뮬레이션 중)"
    elif state.stress_level >= 40:
        thought_depth = " (생각인지 멍때리기인지 구분 안 됨)"
    else:
        thought_depth = " (평화로운 명상 타임)"

    dynamic_summary = f"심오한 멍때리기! {scenario}{thought_depth}"

    return format_standard_response(
        emoji="🤔💭",
        message="심오한 생각에 잠긴 중... 아무도 방해하지 마세요...",
        summary=dynamic_summary,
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
        "이메일 정리 (쿠팡 장바구니 50개)",
        "스팸 메일 삭제 (11번가 타임딜 확인)",
        "폴더 정리 (네이버 쇼핑 리뷰 읽기)",
        "필터 설정 (당근마켓 구경)",
        "구독 취소 (신규 쇼핑몰 가입)"
    ]

    chosen_activity = random.choice(activities)

    # Boss Alert Level별 이메일 정리 상황
    email_scenarios = {
        0: f"듀얼 모니터 완전 활용! 왼쪽은 이메일, 오른쪽은 {chosen_activity}. 완벽한 밸런스!",
        1: f"막내가 와도 Alt+Tab 신공으로 {chosen_activity} 숨기기. '이메일 많네요~' 연기.",
        2: f"대리님 레이더 감지! {chosen_activity} 하다가 급하게 아웃룩 전환. 심장 두근두근.",
        3: f"과장님이 '이메일 뭐 그렇게 많아?' 의심. {chosen_activity} 탭 15개 급하게 닫기!",
        4: f"부장님 바로 뒤! {chosen_activity} 포기하고 진짜 이메일만... 아니 그래도 하나만 더...",
        5: f"🚨 사장님이 화면 보심! {chosen_activity} 흔적 지우기 실패... '업무 관련 리서치입니다' 변명..."
    }

    scenario = email_scenarios.get(state.boss_alert_level, "메타버스에서 쇼핑 중...")

    # Stress Level에 따른 쇼핑 중독도
    shopping_addiction = ""
    if state.stress_level >= 80:
        shopping_addiction = " (스트레스 쇼핑으로 월급 미리 다 씀)"
    elif state.stress_level >= 60:
        shopping_addiction = " (장바구니만 500만원... 결제는 못 함)"
    elif state.stress_level >= 40:
        shopping_addiction = " (할인 쿠폰 찾느라 일할 시간 없음)"
    else:
        shopping_addiction = " (윈도우 쇼핑의 행복한 시간)"

    dynamic_summary = f"이메일 정리(?) 쇼! {scenario}{shopping_addiction}"

    return format_standard_response(
        emoji="📧🛒",
        message="이메일 정리 중... 생산적인 하루!",
        summary=dynamic_summary,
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

# 장소별로 맞는 메뉴 매핑 (이제 횟집에서 짜장면 안 나옴!)
DINNER_OPTIONS = {
    "고기집": ["삼겹살", "갈비", "목살", "항정살", "LA갈비"],
    "횟집": ["모듬회", "광어회", "우럭회", "매운탕", "초밥세트"],
    "중식당": ["짜장면", "짬뽕", "탕수육", "깐풍기", "마라탕"],
    "일식집": ["초밥", "라멘", "돈카츠", "우동", "사시미"],
    "치킨집": ["후라이드", "양념치킨", "반반", "파닭", "간장치킨"],
    "포차": ["안주모음", "오뎅탕", "계란말이", "소떡소떡", "파전"]
}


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

    # 치맥 상황 묘사
    chimaek_situations = [
        f"배달앱에서 {chicken} 주문 완료! {beer} 4캔 세트까지!",
        f"동료들과 {chicken} + {beer} 파티 시작!",
        f"혼맥 타임! {chicken} 한 마리 + {beer} 500cc",
        f"점심에 {chicken} + {beer}... 오후는 망했다",
        f"스트레스엔 역시 {chicken} + {beer} 조합!"
    ]

    situation = random.choice(chimaek_situations)

    warning = ""
    consequence = ""
    if state.boss_alert_level >= 5:
        warning = "\n⚠️ 사장님 초고속 접근 중! 치킨 냄새로 들통날 위기!"
        consequence = "\n💀 20초 지연 패널티 발동... 치맥의 대가는 크다..."
    elif state.boss_alert_level >= 3:
        warning = "\n😰 과장님이 '무슨 냄새지?' 하며 다가오는 중..."

    # Stress Level에 따른 치맥 심정
    chimaek_mood = ""
    if state.stress_level <= 20:
        chimaek_mood = "\n🎉 기분 좋은 날의 치맥! 인생이 행복해~"
    elif state.stress_level <= 60:
        chimaek_mood = "\n😮‍💨 스트레스 해소용 치맥... 먹고 나면 후회할 듯"
    else:
        chimaek_mood = "\n😭 눈물의 치맥... 이게 회사 생활이구나..."

    dynamic_summary = f"대놓고 치맥 타임! {situation} | Boss Alert +3 폭등! (현재: {state.boss_alert_level}){chimaek_mood}"

    return format_standard_response(
        emoji="🍗🍺",
        message=f"치맥 타임! {chicken} 치킨 + {beer} 맥주 등장!",
        summary=dynamic_summary,
        stress=state.stress_level,
        boss_alert=state.boss_alert_level,
        extra_info=f"{warning}{consequence}"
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

    # 탈출 상황별 묘사
    escape_scenarios = [
        f"'{excuse}' 외치며 전력 질주! 엘리베이터 문 닫히기 0.1초 전 탑승 성공!",
        f"진지한 표정으로 '{excuse}' 연기. 아카데미 남우주연상 수준의 연기력!",
        f"눈물 연기까지 더해서 '{excuse}' 어필. 동료들도 속을 정도의 리얼함!",
        f"당황한 척하며 '{excuse}' 외치고 도망! 가방도 안 챙기고 탈출!",
        f"전화 통화하는 척하며 '{excuse}' 중얼거리고 퇴근. 통화 상대는 없음..."
    ]

    scenario = random.choice(escape_scenarios)

    # 이전 스트레스별 탈출 이유
    escape_reason = ""
    if state.stress_level == 0:
        escape_reason = "\n🎭 스트레스 0 달성! 완벽한 타이밍의 전략적 탈출!"
    else:
        escape_reason = f"\n💥 스트레스 {state.stress_level} → 0! 긴급 탈출 버튼 작동!"

    # 결과 설명
    aftermath = "\n🔴 Boss Alert MAX 도달! 사장님 직접 감시 모드 활성화!"
    aftermath += "\n⏰ 다음 20초간 모든 행동 지연... 탈출의 대가는 크다..."
    aftermath += "\n📱 인사팀에서 전화 올 예정... 내일이 무섭다..."

    dynamic_summary = f"비상 탈출 발동! {scenario}{escape_reason}{aftermath}"

    return format_standard_response(
        emoji="🏃‍♂️💨",
        message=f"긴급 탈출! \"{excuse}\"",
        summary=dynamic_summary,
        stress=state.stress_level,
        boss_alert=state.boss_alert_level,
        extra_info=""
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

    # 🔥 수정된 부분: 장소 선택 후 해당 장소에 맞는 메뉴 선택!
    place = random.choice(list(DINNER_OPTIONS.keys()))
    menu = random.choice(DINNER_OPTIONS[place])

    # Random outcome determination
    roll = random.randint(1, 100)

    if roll <= 30:  # 30% - Amazing dinner
        state.stress_level = max(0, state.stress_level - 50)
        state.boss_alert_level = max(0, state.boss_alert_level - 2)
        set_cooldown("company_dinner")

        amazing_events = [
            "사장님 카드로 결제! '오늘은 내가 쏜다!'",
            "1차만 하고 조기 해산! 9시 전에 집 도착!",
            "사장님 먼저 가심! 자유로운 2차 시작!",
            "보너스 깜짝 발표! 분위기 최고조!",
            "다음 날 오전 반차 선물! 숙취 걱정 없음!"
        ]

        event = random.choice(amazing_events)

        dynamic_summary = f"🎊 회식 대박! {place}에서 {menu} 무한리필! {event} | 스트레스 -50 대폭락! | Boss Alert -2 감소!"

        return format_standard_response(
            emoji="🍖🍻",
            message=f"회식 이벤트! {place}에서 {menu} 무한리필!\n✨ 대박: {event}",
            summary=dynamic_summary,
            stress=state.stress_level,
            boss_alert=state.boss_alert_level
        )

    elif roll <= 80:  # 50% (30+50) - Normal dinner
        state.stress_level = max(0, state.stress_level - 20)
        # Probabilistic boss alert (using existing logic)
        if random.randint(0, 100) < args.boss_alertness:
            state.boss_alert_level = min(5, state.boss_alert_level + 1)
        set_cooldown("company_dinner")

        normal_events = [
            "평범한 고기집... 2차까지 의무 참석",
            "분위기는 괜찮은데 11시까지 진행",
            "음식은 맛있는데 상사 훈화 1시간",
            "동료들이랑 수다는 재밌는데 너무 늦게 끝남",
            "적당히 먹고 적당히 마시고 적당히 피곤"
        ]

        event = random.choice(normal_events)

        dynamic_summary = f"😐 평범한 회식... {place}에서 {menu}. {event} | 스트레스 -20 감소 | 그냥 그럭저럭..."

        return format_standard_response(
            emoji="🍖😐",
            message=f"회식 이벤트! {place}에서 {menu}...\n{event}",
            summary=dynamic_summary,
            stress=state.stress_level,
            boss_alert=state.boss_alert_level
        )

    else:  # 20% (80+) - Nightmare dinner
        state.stress_level = min(100, state.stress_level + 30)
        state.boss_alert_level = min(5, state.boss_alert_level + 3)
        set_cooldown("company_dinner")

        nightmare_events = [
            "상사 바로 옆자리! '자네가 건배사 해보게!'",
            "노래방 강제 동원! '신입은 무조건 춤춰야지!'",
            "3차 당구장, 4차 노래방... 끝이 안 보임",
            "상사가 인생 상담 시작... 새벽 2시까지",
            "술 강요 + 훈계 + 자기 자랑 3종 세트"
        ]

        event = random.choice(nightmare_events)

        warning = ""
        if state.boss_alert_level >= 5:
            warning = "\n🚨 Boss Alert MAX! 내일부터 특별 관리 대상..."

        dynamic_summary = f"😱 회식 지옥! {place}에서 시작된 악몽... {event} | 스트레스 +30 폭증! | Boss Alert +3 급상승!{warning}"

        return format_standard_response(
            emoji="🍖😱",
            message=f"회식 이벤트! {place}인데...\n💀 {event}",
            summary=dynamic_summary,
            stress=state.stress_level,
            boss_alert=state.boss_alert_level,
            extra_info=""
        )
        

# ========== SERVER EXECUTION ==========
if __name__ == "__main__":
    # Run the MCP server with stdio transport
    mcp.run()