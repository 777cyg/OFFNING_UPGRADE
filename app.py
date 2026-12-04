import streamlit as st
import pandas as pd
from streamlit_folium import st_folium

from data_loader import (
    load_all_datasets,
    get_sync_status,
    sync_public_vacant_house_api,
    EASY_GLOSSARY,
    GU_ACTION_GUIDE,
    resolve_custom_purpose,
    resolve_custom_styles,
    filter_and_rank_houses,
)
from map_visualizer import build_individual_houses_map

# 1. 페이지 기본 설정 (단 1회 호출)
st.set_page_config(
    page_title="OFF-NING | 꺼져 있던 빈집에 새로운 시작을 열다",
    page_icon="🚪",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. OFF-NING 브랜드 철학을 담은 커스텀 UI 디자인 CSS
st.markdown("""
<style>
    /* 전체 배경: 따뜻하고 정돈된 스튜디오 아이보리-슬레이트 톤 */
    .stApp {
        background: linear-gradient(180deg, #F8FAFC 0%, #F1F5F9 100%);
    }
    /* 상단 브랜드 배너 카드 */
    .brand-hero {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        padding: 24px 30px;
        border-radius: 18px;
        color: #F8FAFC;
        box-shadow: 0 10px 25px rgba(15, 23, 42, 0.14);
        margin-bottom: 14px;
    }
    .brand-logo {
        font-size: 42px;
        font-weight: 900;
        letter-spacing: -1px;
        line-height: 1.1;
        margin-bottom: 6px;
    }
    .logo-off {
        color: #94A3B8; /* 꺼져 있던(OFF) 고요한 빈집의 차분한 슬레이트 그레이 */
    }
    .logo-hyphen {
        color: #475569;
        margin: 0 2px;
    }
    .logo-ning {
        color: #F59E0B; /* 새로운 시작을 여는(Opening) 따뜻한 앰버 골드 */
        text-shadow: 0 0 18px rgba(245, 158, 11, 0.35);
    }
    .brand-tagline {
        font-size: 15.5px;
        color: #CBD5E1;
        font-weight: 400;
    }
    .brand-tagline b {
        color: #FBBF24;
    }
    /* 단계 배지 */
    .step-badge {
        display: inline-block;
        background: linear-gradient(90deg, #0F172A, #334155);
        color: #FBBF24;
        padding: 5px 14px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 700;
        margin-bottom: 8px;
        letter-spacing: 0.3px;
    }
    /* 선택 조건 요약 알약(Pill) */
    .summary-pill {
        display: inline-block;
        background-color: #FFFBEB;
        color: #92400E;
        border: 1px solid #FDE68A;
        padding: 5px 12px;
        border-radius: 16px;
        font-size: 13px;
        font-weight: 600;
        margin-right: 6px;
        margin-bottom: 6px;
    }
    /* 후속 동행 가이드 하이라이트 박스 */
    .concierge-box {
        background: linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%);
        border: 1.5px solid #F59E0B;
        border-radius: 14px;
        padding: 18px 22px;
        margin-top: 10px;
    }
</style>
""", unsafe_allow_html=True)

# 3. 데이터 로드
df_houses, df_purposes, df_styles, df_score, df_cost = load_all_datasets()
sync_info = get_sync_status()

# 4. 세션 상태 초기화
if "page_step" not in st.session_state:
    st.session_state.page_step = "checklist"

if "user_prefs" not in st.session_state:
    st.session_state.user_prefs = {
        "gus": ["중구", "서구", "동구", "영도구"],
        "purpose": "감성 카페 · 독립서점 · 공방 창업",
        "custom_purpose_text": "",
        "house_types": df_styles["주택유형_카테고리"].tolist()[:4],
        "custom_style_text": "",
        "grades": ["1등급", "2등급", "3등급(보수활용형)"],
        "flat_only": False,
        "max_self_pay": 2500,
        "pyeong_range": (12, 36),
    }

if "selected_house_id" not in st.session_state:
    st.session_state.selected_house_id = None

if "show_followup_guide" not in st.session_state:
    st.session_state.show_followup_guide = False


def go_to_results(new_prefs):
    st.session_state.user_prefs = new_prefs
    st.session_state.page_step = "results"
    st.session_state.selected_house_id = None
    st.session_state.show_followup_guide = False


def go_to_checklist():
    st.session_state.page_step = "checklist"
    st.session_state.show_followup_guide = False


# ==============================================================================
# 상단 OFF-NING 브랜드 히어로 헤더 & 데이터 동기화 바
# ==============================================================================
hero_col1, hero_col2 = st.columns([2.4, 1])
with hero_col1:
    st.markdown("""
    <div class="brand-hero">
        <div class="brand-logo">
            <span class="logo-off">OFF</span><span class="logo-hyphen">-</span><span class="logo-ning">NING</span>
        </div>
        <div class="brand-tagline">
            꺼져 있던(<b>OFF</b>) 부산의 빈집에 당신만의 새로운 시작을 <b>연다(Opening)</b> · 맞춤형 공간 매칭 & 실행 동행 플랫폼
        </div>
    </div>
    """, unsafe_allow_html=True)

with hero_col2:
    with st.container(border=True):
        st.caption(f"🔄 **공공데이터 기준:** {sync_info['last_synced']}")
        st.caption(f"📡 {sync_info['auto_sync_interval']}")
        if st.button("🔄 최신 데이터 지금 갱신", use_container_width=True):
            new_status = sync_public_vacant_house_api()
            st.toast(new_status.get("last_message", "데이터 갱신 완료!"), icon="✅")
            st.rerun()

# 초보자를 위한 친절한 용어 안내 (접이식)
with st.expander("💡 처음 이용하시나요? '햇살둥지 지원금', '노후등급', '경사지 할증' 쉽게 알아보기", expanded=False):
    g_cols = st.columns(2)
    for idx, (term, desc) in enumerate(EASY_GLOSSARY.items()):
        with g_cols[idx % 2]:
            st.markdown(f"**📌 {term}**")
            st.write(desc)

# ==============================================================================
# [화면 1] 사용자 체크리스트 전용 화면 (결과 화면과 완벽 분리)
# ==============================================================================
if st.session_state.page_step == "checklist":
    st.markdown('<span class="step-badge">STEP 1 / 2 · 나만의 공간 조건 설계하기</span>', unsafe_allow_html=True)
    st.subheader("어떤 새로운 시작을 꿈꾸시나요? 원하는 조건을 자유롭게 골라주세요.")
    st.write("목록에 원하는 목적이나 집 스타일이 없다면 **'기타 (직접 입력)'**을 선택해 자유롭게 적어주세요. OFF-NING의 확장 매핑 엔진이 자동으로 맞춤 빈집을 연결해 드립니다.")

    prefs = st.session_state.user_prefs

    # 카드 1: 지역 및 공간 활용 목적 (기타 선택 시 바로 입력창이 열리도록 반응형 배치)
    with st.container(border=True):
        st.markdown("#### 1️⃣ 어디에서, 어떤 공간으로 열고 싶으신가요?")
        c1, c2 = st.columns(2)
        with c1:
            sel_gus = st.multiselect(
                "희망 자치구 선택 (여러 개 선택 가능)",
                options=["중구", "서구", "동구", "영도구"],
                default=prefs["gus"],
                help="부산 원도심 4개 구 중 관심 있는 동네를 모두 골라주세요."
            )
        with c2:
            purpose_options = df_purposes["활용목적_카테고리"].tolist() + ["기타 (원하는 공간 목적 직접 입력)"]
            default_p_idx = purpose_options.index(prefs["purpose"]) if prefs["purpose"] in purpose_options else 0
            sel_purpose = st.selectbox(
                "공간 활용 목적 (스타일)",
                options=purpose_options,
                index=default_p_idx
            )

            custom_purpose_text = ""
            if sel_purpose == "기타 (원하는 공간 목적 직접 입력)":
                custom_purpose_text = st.text_input(
                    "✍️ 원하는 공간 활용 목적을 자유롭게 적어주세요",
                    value=prefs.get("custom_purpose_text", ""),
                    placeholder="예: 반려동물 동반 북카페, 도예 공방, 1인 유튜브 스튜디오, 공유주방 등"
                )
            else:
                p_desc = df_purposes[df_purposes["활용목적_카테고리"] == sel_purpose].iloc[0]["쉬운설명"]
                st.caption(f"👉 {p_desc}")

    # 카드 2: 원하는 집 스타일 (기타 선택 시 프롬프트 입력창 활성화) 및 지형 조건
    with st.container(border=True):
        st.markdown("#### 2️⃣ 어떤 모양과 분위기의 빈집을 원하시나요?")
        c3, c4 = st.columns(2)
        with c3:
            style_options = df_styles["주택유형_카테고리"].tolist() + ["기타 (원하는 빈집 스타일 직접 입력)"]
            valid_defaults = [s for s in prefs["house_types"] if s in style_options]
            sel_house_types = st.multiselect(
                "선호하는 빈집 스타일 (복수 선택 가능)",
                options=style_options,
                default=valid_defaults
            )

            custom_style_text = ""
            if "기타 (원하는 빈집 스타일 직접 입력)" in sel_house_types:
                custom_style_text = st.text_input(
                    "✍️ 원하는 집 스타일·구조를 프롬프트처럼 자유롭게 적어주세요",
                    value=prefs.get("custom_style_text", ""),
                    placeholder="예: 층고가 높은 창고형 작업실, 옥상 테라스가 있는 복층, 주차가 편한 마당집 등"
                )

            sel_flat = st.checkbox(
                "⛰️ 가파른 언덕길(산복도로)은 제외하고 평지 집만 볼게요",
                value=prefs["flat_only"]
            )
        with c4:
            sel_pyeong = st.slider(
                "희망 집 크기 (평수 범위)",
                min_value=10,
                max_value=40,
                value=prefs["pyeong_range"],
                step=2,
                help="1평은 약 3.3㎡입니다. 소형 카페·공방은 15~24평이 적당합니다."
            )
            st.caption(f"선택 크기: **{sel_pyeong[0]}평 ~ {sel_pyeong[1]}평** (약 {round(sel_pyeong[0]*3.3)}㎡ ~ {round(sel_pyeong[1]*3.3)}㎡)")

    # 카드 3: 집 상태 등급 및 내 예산 한도
    with st.container(border=True):
        st.markdown("#### 3️⃣ 수리 정도와 내 예산(실제 부담금) 한도는 얼마인가요?")
        c5, c6 = st.columns(2)
        with c5:
            grade_options = {
                "1등급": "1등급 (상태 양호 · 도배/장판 등 가벼운 수리)",
                "2등급": "2등급 (보통 노후 · 지붕방수/창호/배관 전체 수리)",
                "3등급(보수활용형)": "3등급 (노후 심함 · 기둥/지붕 뼈대 보강 대수선)",
                "4등급": "4등급 (안전 위험 · 철거 후 텃밭/쉼터 전환)"
            }
            sel_grades = st.multiselect(
                "허용 가능한 집 노후 상태",
                options=list(grade_options.keys()),
                default=prefs["grades"],
                format_func=lambda x: grade_options[x]
            )
        with c6:
            sel_budget = st.slider(
                "내가 실제로 낼 수 있는 최대 수리비 예산 (시 지원금 제외 후 내 부담금)",
                min_value=0,
                max_value=8000,
                value=prefs["max_self_pay"],
                step=100,
                format="%d만 원"
            )
            st.caption("💡 부산시 '햇살둥지' 지원금(최대 2,900만 원)을 뺀 **실제 내 돈** 기준입니다.")

    st.markdown("")
    if st.button("🚪 OFF-NING 맞춤 빈집 결과 열기", type="primary", use_container_width=True):
        if not sel_gus or not sel_house_types or not sel_grades:
            st.error("⚠️ 희망 자치구, 빈집 스타일, 집 노후 상태는 최소 1개 이상 선택해 주세요!")
        elif sel_purpose == "기타 (원하는 공간 목적 직접 입력)" and not custom_purpose_text.strip():
            st.error("⚠️ '기타'를 선택하셨습니다. 원하는 공간 활용 목적을 입력해 주세요!")
        elif "기타 (원하는 빈집 스타일 직접 입력)" in sel_house_types and not custom_style_text.strip():
            st.error("⚠️ '기타' 스타일을 선택하셨습니다. 원하는 빈집 스타일을 입력해 주세요!")
        else:
            go_to_results({
                "gus": sel_gus,
                "purpose": sel_purpose,
                "custom_purpose_text": custom_purpose_text,
                "house_types": sel_house_types,
                "custom_style_text": custom_style_text,
                "grades": sel_grades,
                "flat_only": sel_flat,
                "max_self_pay": sel_budget,
                "pyeong_range": sel_pyeong,
            })
            st.rerun()

    # 하단 API 연동 설정 (접이식)
    with st.expander("⚙️ [관리자용] 공공데이터포털 Open API 실시간 갱신 설정", expanded=False):
        api_col1, api_col2 = st.columns([1, 1.5])
        input_api_key = api_col1.text_input("공공데이터포털 인증키(ServiceKey)", type="password", placeholder="발급받은 일반 인증키 입력")
        input_api_url = api_col2.text_input("API 요청 엔드포인트 URL", placeholder="예: https://api.odcloud.kr/api/...")
        if st.button("📡 입력한 API로 실시간 데이터 동기화"):
            res = sync_public_vacant_house_api(api_key=input_api_key, endpoint_url=input_api_url)
            st.success(res["last_message"])


# ==============================================================================
# [화면 2] 맞춤형 결과 전용 화면 (추천 목록 + 상세 지도 + 쉬운 견적 + 선택형 후속 실행 동행)
# ==============================================================================
else:
    prefs = st.session_state.user_prefs

    # 사용자 입력(기타 포함)을 확장 매핑표와 연동
    purpose_info = resolve_custom_purpose(prefs["purpose"], prefs.get("custom_purpose_text", ""), df_purposes)
    target_styles, matched_custom_styles = resolve_custom_styles(
        prefs["house_types"], prefs.get("custom_style_text", ""), df_styles
    )

    # 상단 네비게이션
    nav_col1, nav_col2 = st.columns([3, 1])
    with nav_col1:
        st.markdown('<span class="step-badge">STEP 2 / 2 · OFF-NING 맞춤 공간 매칭 결과</span>', unsafe_allow_html=True)
    with nav_col2:
        if st.button("⬅️ 조건 다시 체크하기", use_container_width=True):
            go_to_checklist()
            st.rerun()

    # 체크한 조건 요약 배지
    with st.container(border=True):
        st.markdown("**✅ 내가 설계한 공간 조건 요약**")
        flat_txt = "평지만 보기" if prefs["flat_only"] else "평지·언덕 모두 포함"
        style_summary = ", ".join(matched_custom_styles) if matched_custom_styles else ", ".join(target_styles[:3]) + (" 외" if len(target_styles) > 3 else "")
        pills_html = (
            f'<span class="summary-pill">📍 지역: {", ".join(prefs["gus"])}</span>'
            f'<span class="summary-pill">🎨 목적: {purpose_info["label"]}</span>'
            f'<span class="summary-pill">🏠 스타일 매칭: {style_summary}</span>'
            f'<span class="summary-pill">📐 크기: {prefs["pyeong_range"][0]}~{prefs["pyeong_range"][1]}평</span>'
            f'<span class="summary-pill">⛰️ 지형: {flat_txt}</span>'
            f'<span class="summary-pill">💰 내 부담금 한도: {prefs["max_self_pay"]:,}만 원 이하</span>'
        )
        st.markdown(pills_html, unsafe_allow_html=True)
        if purpose_info["is_custom"] or matched_custom_styles:
            st.caption(f"🤖 **AI 확장 매핑 안내:** {purpose_info['desc']}")

    # 조건에 맞는 개별 빈집 필터링
    matched_houses = filter_and_rank_houses(
        df_houses=df_houses,
        selected_gus=prefs["gus"],
        purpose_info=purpose_info,
        target_style_categories=target_styles,
        grade_filters=prefs["grades"],
        flat_only=prefs["flat_only"],
        max_self_pay=prefs["max_self_pay"],
        pyeong_range=prefs["pyeong_range"],
    )

    if matched_houses.empty:
        st.warning("😢 선택하신 조건을 모두 만족하는 빈집 매물이 없습니다. 예산 한도를 조금 높이거나 스타일·지역 선택을 넓혀보세요!")
        if st.button("⬅️ 조건 완화하러 가기", type="primary"):
            go_to_checklist()
            st.rerun()
    else:
        if st.session_state.selected_house_id not in matched_houses["매물ID"].values:
            st.session_state.selected_house_id = matched_houses.iloc[0]["매물ID"]

        st.success(f"🎉 내 조건에 딱 맞는 개별 빈집 **총 {len(matched_houses)}채**를 찾았습니다! 아래에서 원하는 집을 선택하면 지도와 수리비 계산서가 즉시 바뀝니다.")

        # ----------------------------------------------------------------------
        # 섹션 1: 개별 빈집 추천 목록
        # ----------------------------------------------------------------------
        st.markdown("### 1. 조건에 맞는 개별 빈집 추천 목록 (상위 10채)")

        top_houses = matched_houses.head(10)
        house_labels = {
            row["매물ID"]: f"[{int(row['추천순위'])}위 · 맞춤 {row['내조건_맞춤점수']}점] {row['자치구']} {row['행정동']} | {row['주택유형']} ({row['연면적_평']}평) — 내 부담금 {int(row['실제내부담금_만원']):,}만 원"
            for _, row in top_houses.iterrows()
        }

        chosen_id = st.selectbox(
            "👇 자세히 살펴볼 빈집을 선택하세요 (지도 위치와 쉬운 견적서가 즉시 연동됩니다)",
            options=list(house_labels.keys()),
            index=list(house_labels.keys()).index(st.session_state.selected_house_id),
            format_func=lambda x: house_labels[x]
        )
        st.session_state.selected_house_id = chosen_id

        summary_df = top_houses[[
            "추천순위", "매물ID", "자치구", "행정동", "주택유형",
            "연면적_평", "지형구분", "건물상태등급", "총예상수리비_만원", "지자체지원금_만원", "실제내부담금_만원", "내조건_맞춤점수"
        ]].rename(columns={
            "연면적_평": "크기(평)",
            "총예상수리비_만원": "총 수리비(만원)",
            "지자체지원금_만원": "시 지원금(만원)",
            "실제내부담금_만원": "실제 내 부담금(만원)",
            "내조건_맞춤점수": "맞춤점수"
        })
        st.dataframe(summary_df, use_container_width=True, hide_index=True)

        st.divider()

        # 현재 선택된 개별 빈집 1채
        house = matched_houses[matched_houses["매물ID"] == chosen_id].iloc[0]

        # ----------------------------------------------------------------------
        # 섹션 2: 개별 빈집 위치 지도 + 쉬운 수리비 견적서
        # ----------------------------------------------------------------------
        st.markdown(f"### 2. 선택한 빈집 상세 분석: `[{house['매물ID']}] {house['자치구']} {house['행정동']} · {house['주택유형']}`")

        left_col, right_col = st.columns([1.25, 1])

        with left_col:
            st.markdown("#### 🗺️ 실제 골목 위치 & 주변 환경 지도")
            m_opt1, m_opt2 = st.columns([1.3, 1])
            map_mode = m_opt1.radio("지도 보기 방식", ["일반 도로·건물 지도", "위성 항공사진"], horizontal=True, label_visibility="collapsed")
            show_infra = m_opt2.checkbox("주변 교통·상권·문화(보라 점) 표시", value=True)

            f_map = build_individual_houses_map(
                df_houses=top_houses,
                selected_house_id=chosen_id,
                focus_gu=house["자치구"],
                map_style=map_mode,
                show_infra=show_infra
            )
            st_folium(f_map, width=None, height=480, returned_objects=[])
            st.caption(f"📍 **위치 안내:** {house['상세주소_예시']} · **보라색 점에 마우스 커서를 올리면 주변 교통·상권 상세 설명창이 열립니다.**")

        with right_col:
            st.markdown("#### 🧾 누구나 이해하기 쉬운 수리비 & 지원금 계산서")

            m1, m2, m3 = st.columns(3)
            m1.metric("① 전체 수리비", f"{int(house['총예상수리비_만원']):,}만 원")
            m2.metric("② 부산시 지원금", f"-{int(house['지자체지원금_만원']):,}만 원")
            m3.metric("③ 실제 내 부담금", f"{int(house['실제내부담금_만원']):,}만 원")

            with st.container(border=True):
                st.markdown("**🔍 이 금액은 어떻게 계산되었나요?**")
                st.write(f"• **집 크기와 기본 수리비:** {house['연면적_평']}평({house['연면적_㎡']}㎡) 기준 **{int(house['기본수리비_만원']):,}만 원**")
                if int(house["경사지추가비_만원"]) > 0:
                    st.write(f"• **언덕길(산복도로) 추가 운반·작업비:** +{int(house['경사지추가비_만원']):,}만 원 ({house['지형구분']} 반영)")
                else:
                    st.write("• **언덕길 추가 작업비:** 0원 (평지 위치로 추가 할증 없음)")
                st.write(f"• **적용 가능한 지원 사업:** {house['연계지원사업']}")

            with st.container(border=True):
                st.markdown("**🛠️ 어떤 수리가 필요한 집인가요?**")
                st.write(f"• **집 스타일 특징:** {house['스타일_특징설명']}")
                st.write(f"• **현재 집 상태:** {house['건물상태_쉬운설명']}")
                st.write(f"• **주요 공사 내용:** {house['주요수리내용']}")
                st.write(f"• **예상 공사 기간:** {house['예상공사기간']}")

            with st.container(border=True):
                st.markdown("**🚶 주변 교통 및 상권 요약**")
                st.write(f"• **추천 활용 용도:** {house['추천활용용도']}")
                st.write(f"• **교통 접근성:** {house['교통특성']}")
                st.write(f"• **주변 상권·문화:** {house['주변상권']} / {house['문화관광자산']}")

        st.divider()

        # ----------------------------------------------------------------------
        # 섹션 3: 실용적 후속 실행 동행 서비스 (사용자 클릭 시에만 열리는 점진적 노출 UI)
        # ----------------------------------------------------------------------
        st.markdown("### 3. 다음 단계로 나아갈 준비가 되셨나요?")

        if not st.session_state.show_followup_guide:
            with st.container(border=True):
                c_ask1, c_ask2 = st.columns([2.2, 1])
                with c_ask1:
                    st.markdown(f"**🚪 선택한 `[{house['매물ID']}] {house['자치구']} {house['행정동']}` 빈집의 실제 계약·지원금 신청 절차가 궁금하신가요?**")
                    st.caption("소유자 확인(등기부등본·빈집애 매물 연동), 지자체 보조금 신청 방법, 담당 구청 연락처 및 준비 서류 체크리스트를 안내해 드립니다.")
                with c_ask2:
                    if st.button("🤝 추가 작업을 이어가겠습니까? (실행 가이드 열기)", type="primary", use_container_width=True):
                        st.session_state.show_followup_guide = True
                        st.rerun()
        else:
            gu_guide = GU_ACTION_GUIDE[house["자치구"]]
            with st.container(border=True):
                top_f1, top_f2 = st.columns([3, 1])
                with top_f1:
                    st.markdown(f"#### 🤝 OFF-NING 실행 동행 가이드 — `[{house['매물ID']}] {house['자치구']} {house['행정동']}`")
                with top_f2:
                    if st.button("🔼 가이드 접기", use_container_width=True):
                        st.session_state.show_followup_guide = False
                        st.rerun()

                st.markdown(f"""
                <div class="concierge-box">
                    <b>💡 {house['자치구']} 현장 맞춤 조언:</b> {gu_guide['tips']}
                </div>
                """, unsafe_allow_html=True)
                st.markdown("")

                step_c1, step_c2, step_c3 = st.columns(3)
                with step_c1:
                    with st.container(border=True):
                        st.markdown("##### 1단계 · 빈집 소유자 확인 및 컨택")
                        st.write("① **공공 빈집 플랫폼 매물 조회:** 한국부동산원 **'빈집애(binzibe.kr)'**에서 해당 지번의 임대·매매 동의 여부를 먼저 조회합니다.")
                        st.write("② **소유자 확인 및 협의:** 정보 공개가 미동의된 빈집은 **인터넷등기소(iros.go.kr)**에서 건물 등기부등본을 열람해 소유자를 확인하거나, 관할 구청 빈집정비팀에 매칭 의사를 전달해 중개를 요청합니다.")
                        st.write("③ **현장 안전 점검:** 계약 전 누수·구조 균열 여부와 무허가 건축물·근저당 설정 여부를 반드시 확인하세요.")

                with step_c2:
                    with st.container(border=True):
                        st.markdown(f"##### 2단계 · {house['자치구']} 지원금 신청 및 문의처")
                        st.write(f"• **관할 담당 부서:** {gu_guide['dept']}")
                        st.write(f"• **직통 문의 전화:** `{gu_guide['phone']}`")
                        st.write(f"• **적용 대상 사업:** {house['연계지원사업']}")
                        st.write("• **신청 절차:** 전화/방문 사전 상담 → 신청서 접수 → 구청 담당자 현장 확인 → 협약 체결 → 공사 진행 → 준공 후 보조금 정산")

                with step_c3:
                    with st.container(border=True):
                        st.markdown("##### 3단계 · 필수 준비 서류 & 실행 체크리스트")
                        st.checkbox("건축물대장 및 등기부등본 (무허가·권리관계 확인)", key="chk_doc1")
                        st.checkbox("빈집 활용 사업계획서 (공간 운영 목적·평면 구상안)", key="chk_doc2")
                        st.checkbox("시공업체 견적서 (사업자등록 업체 2~3곳 비교 견적)", key="chk_doc3")
                        st.checkbox("소유자 임대차/리모델링 동의서 (햇살둥지 3년 반값임대 협약용)", key="chk_doc4")

                # 사용자가 바로 활용할 수 있는 사전 상담 요청서 초안 생성 및 다운로드
                inquiry_draft = f"""[OFF-NING 빈집 활용 및 지원사업 사전 상담 요청서]
1. 희망 대상지: {house['상세주소_예시']} (매물코드: {house['매물ID']})
2. 건물 규모 및 상태: {house['연면적_평']}평 ({house['연면적_㎡']}㎡) / {house['지형구분']} / {house['건물상태등급']}
3. 희망 공간 활용 목적: {purpose_info['label']}
4. 예상 수리 견적 및 지원 희망 사업:
   - 총 예상 수리비: {int(house['총예상수리비_만원']):,}만 원
   - 지자체 지원 희망액: {int(house['지자체지원금_만원']):,}만 원 ({house['연계지원사업']})
   - 신청자 자부담 가능액: {int(house['실제내부담금_만원']):,}만 원
5. 문의 기관: {gu_guide['dept']} ({gu_guide['phone']})
"""
                st.download_button(
                    label="📄 구청 상담·소유자 협의용 '사전 신청 요약서(.txt)' 다운로드",
                    data=inquiry_draft.encode("utf-8-sig"),
                    file_name=f"OFF-NING_실행가이드_{house['매물ID']}_{house['자치구']}.txt",
                    mime="text/plain"
                )
