import folium
from folium.features import DivIcon

GU_CENTER = {
    "전체": ([35.1035, 129.0355], 13),
    "중구": ([35.1055, 129.0315], 15),
    "서구": ([35.0985, 129.0175], 14),
    "동구": ([35.1255, 129.0435], 14),
    "영도구": ([35.0845, 129.0535], 14),
}

INFRA_POINTS = [
    {
        "gu": "중구", "name": "보수동 책방골목", "cat": "문화·관광",
        "lat": 35.1043, "lon": 129.0258,
        "summary": "독립출판·북카페·문화 살롱 창업 최적지",
        "detail": "국제시장·부평깡통시장 관광 동선과 연결되어 주말·평일 문화 체험객 유입이 활발합니다."
    },
    {
        "gu": "중구", "name": "중앙역·남포역 (도시철도 1호선)", "cat": "교통 인프라",
        "lat": 35.1010, "lon": 129.0355,
        "summary": "1호선 초역세권 및 다수 시내버스 환승 거점",
        "detail": "도보 3~7분 내 지하철 이용이 가능하며 광복로·영도대교 방면 버스 노선이 집중되어 있습니다."
    },
    {
        "gu": "중구", "name": "국제시장·부평깡통시장 핵심상권", "cat": "상권·생활",
        "lat": 35.1018, "lon": 129.0268,
        "summary": "연중 관광객·로컬 소비자가 붐비는 최대 상권",
        "detail": "식음료(F&B), 로컬 굿즈, 체험형 공방 운영 시 자연 유동인구 유입 효과가 뛰어납니다."
    },
    {
        "gu": "서구", "name": "아미동 비석문화마을·임시수도기념관", "cat": "문화·관광",
        "lat": 35.0972, "lon": 129.0118,
        "summary": "근현대 역사 스토리텔링 골목 투어 거점",
        "detail": "감성 사진·역사 탐방객 방문이 꾸준해 소규모 전시·아카이브 카페·작업실과 잘 어울립니다."
    },
    {
        "gu": "서구", "name": "토성역·동대신역 & 대학·병원권", "cat": "교통·상권",
        "lat": 35.1035, "lon": 129.0185,
        "summary": "1호선 역세권 + 동아대·부산대병원 유동인구 밀집지",
        "detail": "대학생 1인 가구와 의료진 수요가 탄탄해 청년 셰어하우스(햇살둥지)·스터디 카페에 유리합니다."
    },
    {
        "gu": "서구", "name": "송도해수욕장·해상케이블카", "cat": "문화·관광",
        "lat": 35.0762, "lon": 129.0195,
        "summary": "사계절 해양 관광객·가족 방문객 밀집 명소",
        "detail": "해안 산책로 접근성이 뛰어나 가족 체험 공간이나 오션뷰 스테이·카페 운영에 적합합니다."
    },
    {
        "gu": "동구", "name": "초량 이바구길·168계단 & 정란각", "cat": "문화·관광",
        "lat": 35.1182, "lon": 129.0365,
        "summary": "모노레일·북항 조망을 품은 산복도로 로컬 관광 코스",
        "detail": "KTX 부산역과 바로 연결되며 근대 건축물과 연계한 감성 카페·아트스테이 수요가 높습니다."
    },
    {
        "gu": "동구", "name": "KTX 부산역 & 북항 친수공원", "cat": "교통·개발",
        "lat": 35.1152, "lon": 129.0422,
        "summary": "전국 철도 관문(KTX) + 북항 재개발 수변 공원 직결지",
        "detail": "타지역 관광객·워케이션 이용객의 첫 관문이자 미래 상권 확장성이 가장 큰 거점입니다."
    },
    {
        "gu": "영도구", "name": "흰여울문화마을·절영해안산책로", "cat": "문화·관광",
        "lat": 35.0788, "lon": 129.0442,
        "summary": "독립서점·공방·오션뷰 카페가 밀집한 해안 예술 마을",
        "detail": "SNS 명소로 청년·관광객 방문이 폭발적이며 소형 빈집을 감성 상점으로 재생한 사례가 풍부합니다."
    },
    {
        "gu": "영도구", "name": "피아크(P.ARK)·아르떼뮤지엄·깡깡이예술마을", "cat": "문화·상권",
        "lat": 35.0835, "lon": 129.0675,
        "summary": "대형 복합문화전시관·공공예술 마을 연계 거점",
        "detail": "대형 전시관 방문객의 골목 유입 효과가 커 창작 스튜디오·로컬 샵 입지로 각광받고 있습니다."
    },
    {
        "gu": "영도구", "name": "남항시장·영선교차로 생활상권", "cat": "상권·교통",
        "lat": 35.0868, "lon": 129.0422,
        "summary": "영도대교·다수 버스 노선이 모이는 영도 중심 상권",
        "detail": "평지 도로변 접근성이 양호해 주민 커뮤니티 공간이나 실속형 로컬 창업에 알맞습니다."
    },
]


def build_individual_houses_map(
    df_houses,
    selected_house_id=None,
    focus_gu="전체",
    map_style="일반 도로·건물 지도",
    show_infra=True
):
    """추천된 개별 빈집 한 채 한 채와 주변 교통·상권·문화 인프라를 가로형 가독성 카드로 시각화"""
    if selected_house_id and not df_houses.empty:
        sel = df_houses[df_houses["매물ID"] == selected_house_id]
        if not sel.empty:
            center = [float(sel.iloc[0]["위도"]), float(sel.iloc[0]["경도"])]
            zoom = 16
        else:
            center, zoom = GU_CENTER.get(focus_gu, GU_CENTER["전체"])
    elif len(df_houses) > 0:
        center = [float(df_houses["위도"].mean()), float(df_houses["경도"].mean())]
        zoom = 14 if focus_gu != "전체" else 13
    else:
        center, zoom = GU_CENTER.get(focus_gu, GU_CENTER["전체"])

    m = folium.Map(location=center, zoom_start=zoom, tiles=None, control_scale=True)

    if "일반" in map_style:
        folium.TileLayer(
            tiles="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
            attr="© OpenStreetMap contributors",
            name="일반 지도"
        ).add_to(m)
    else:
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Tiles © Esri",
            name="위성 항공사진"
        ).add_to(m)

    grade_color = {
        "1등급": "green",
        "2등급": "orange",
        "3등급(보수활용형)": "red",
        "4등급": "gray",
    }

    for _, h in df_houses.iterrows():
        is_sel = (h["매물ID"] == selected_house_id)
        g_code = h["건물상태등급"]
        pin_color = "blue" if is_sel else grade_color.get(g_code, "orange")
        pin_icon = "star" if is_sel else "home"

        popup_html = f"""
        <div style="width:270px; font-family:'Pretendard','Malgun Gothic',sans-serif; font-size:12.5px; line-height:1.5; word-break:keep-all;">
            <div style="font-weight:800; font-size:13.5px; color:#0f172a; margin-bottom:2px;">
                🏠 [{h['매물ID']}] {h['주택유형']}
            </div>
            <div style="color:#64748b; font-size:11.5px; margin-bottom:6px;">{h['상세주소_예시']}</div>
            <div style="background:#f8fafc; padding:7px 9px; border-radius:8px; border:1px solid #e2e8f0;">
                • <b>크기/지형:</b> {h['연면적_평']}평({h['연면적_㎡']}㎡) · {h['지형구분']}<br>
                • <b>건물 상태:</b> {h['건물상태등급']}<br>
                • <b>총 수리비:</b> {int(h['총예상수리비_만원']):,}만 원 (지원 -{int(h['지자체지원금_만원']):,}만)<br>
                • <b style="color:#d90429;">실제 내 부담금: {int(h['실제내부담금_만원']):,}만 원</b>
            </div>
        </div>
        """

        folium.Marker(
            location=[h["위도"], h["경도"]],
            tooltip=folium.Tooltip(
                f"<div style='white-space:nowrap; font-size:12px;'><b>🏠 [{h['매물ID']}] {h['자치구']} {h['행정동']}</b> · {h['연면적_평']}평 · 내 부담 <b>{int(h['실제내부담금_만원']):,}만원</b></div>",
                sticky=True
            ),
            popup=folium.Popup(popup_html, max_width=310),
            icon=folium.Icon(color=pin_color, icon=pin_icon, prefix="glyphicon")
        ).add_to(m)

        if is_sel or int(h["추천순위"]) <= 3:
            badge_bg = "#0f172a" if is_sel else "rgba(30, 41, 59, 0.88)"
            star_txt = "★ 선택됨 · " if is_sel else f"{int(h['추천순위'])}위 · "
            folium.Marker(
                location=[h["위도"], h["경도"]],
                icon=DivIcon(
                    icon_size=(180, 32),
                    icon_anchor=(90, -8),
                    html=f"""
                    <div style="
                        background:{badge_bg};
                        color:#fff;
                        font-size:11px;
                        font-weight:700;
                        padding:3px 8px;
                        border-radius:10px;
                        border:1.5px solid #38bdf8;
                        text-align:center;
                        white-space:nowrap;
                        box-shadow:0 2px 6px rgba(0,0,0,0.35);
                    ">
                        {star_txt}{h['매물ID']} ({int(h['실제내부담금_만원']):,}만원)
                    </div>
                    """
                )
            ).add_to(m)

    # 주변 교통·상권·문화 인프라 보라 점: 가로형 요약 카드(넓은 폭 + keep-all)로 세로 길어짐 방지
    if show_infra:
        for p in INFRA_POINTS:
            if focus_gu != "전체" and p["gu"] != focus_gu:
                continue

            # 마우스 호버 시 간결한 2줄 요약 툴팁
            hover_tooltip = f"""
            <div style="
                font-family: 'Pretendard', 'Malgun Gothic', sans-serif;
                font-size: 12px;
                line-height: 1.45;
                white-space: nowrap;
                padding: 2px 4px;
            ">
                <span style="color:#7e22ce; font-weight:800;">📍 [{p['cat']}] {p['name']}</span><br>
                <span style="color:#334155;">{p['summary']} (클릭 시 상세보기)</span>
            </div>
            """

            # 클릭 시 가로로 넓고 한눈에 읽히는 요약 카드 팝업 (width: 310px 고정으로 세로 줄바꿈 최소화)
            click_popup = f"""
            <div style="
                width: 310px;
                font-family: 'Pretendard', 'Malgun Gothic', sans-serif;
                font-size: 12.5px;
                line-height: 1.5;
                word-break: keep-all;
                padding: 2px;
            ">
                <div style="display:flex; align-items:center; gap:6px; margin-bottom:5px;">
                    <span style="background:#f3e8ff; color:#7e22ce; font-weight:700; font-size:11px; padding:2px 7px; border-radius:6px;">
                        {p['cat']}
                    </span>
                    <span style="font-weight:800; font-size:13.5px; color:#0f172a;">
                        {p['name']}
                    </span>
                </div>
                <div style="font-weight:700; color:#1e293b; background:#faf5ff; padding:6px 8px; border-radius:6px; border-left:3px solid #9333ea; margin-bottom:5px;">
                    {p['summary']}
                </div>
                <div style="color:#475569; font-size:12px;">
                    {p['detail']}
                </div>
            </div>
            """

            folium.CircleMarker(
                location=[p["lat"], p["lon"]],
                radius=9,
                color="#ffffff",
                weight=2,
                fill=True,
                fill_color="#9333ea",
                fill_opacity=0.92,
                tooltip=folium.Tooltip(hover_tooltip, sticky=True),
                popup=folium.Popup(click_popup, max_width=350)
            ).add_to(m)

    legend_html = """
    <div style="
        position: fixed;
        bottom: 20px; left: 20px; z-index: 9999;
        background-color: rgba(255, 255, 255, 0.96);
        padding: 10px 14px;
        border-radius: 12px;
        border: 1px solid #cbd5e1;
        font-size: 12px;
        line-height: 1.6;
        box-shadow: 0 4px 12px rgba(0,0,0,0.12);
    ">
        <b>🗺️ OFF-NING 공간 지도 안내</b><br>
        <span style="color:#0284c7;">📍 파란 핀:</span> 현재 자세히 보는 빈집<br>
        <span style="color:#16a34a;">🏠 초록 핀:</span> 1등급 · <span style="color:#ea580c;">🏠 주황:</span> 2등급 · <span style="color:#dc2626;">🏠 빨강:</span> 3등급<br>
        <span style="color:#9333ea;">● 보라 점:</span> 주변 교통·상권·문화 (커서/클릭 확인)
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))
    return m
