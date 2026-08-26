import streamlit as st
from google import genai
from PIL import Image  # 画像を扱うための標準的なライブラリ

# 1. タイトル
st.title("🧶 画像も読めるAI編み物チャット")
st.caption("編み物の写真や図を見せてアドバイスをもらおう！")

# 2. Geminiのクライアント準備
client = genai.Client(
    api_key=st.secrets["GOOGLE_API_KEY"])

# 3. リセットボタン
if st.sidebar.button("🗑️ 会話をリセット"):
    st.session_state.messages = []
    st.rerun()

mode = st.sidebar.selectbox(
    "AIの診断モード",
    ["🧶 デザイン・編み方のアドバイス", "🔍 写真から編み目の間違い・ほつれ診断"]
)

# 4. 履歴の初期化
if "messages" not in st.session_state:
    st.session_state.messages = []

# 5. 過去の会話を画面に表示
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        # もし画像が保存されていたら画像も一緒に表示する
        if "image" in msg and msg["image"] is not None:
            st.image(msg["image"], width=300)
        st.write(msg["content"])

# 6. 【新機能】画像をアップロードするボタンを配置
uploaded_file = st.file_uploader(
    "編み物の写真や図面があればアップロード（任意）", type=["jpg", "png", "jpeg"])

# 7. チャット入力とAI通信
if user_input := st.chat_input("編み物について質問してね！"):

    # アップロードされた画像があれば、PILで開く
    img = None
    if uploaded_file is not None:
        img = Image.open(uploaded_file)

    # ① ユーザーの入力を画面に表示＆記憶ノートに保存
    with st.chat_message("user"):
        if img is not None:
            st.image(img, width=300)
        st.write(user_input)

    # 履歴（画像も含む）を保存
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "image": img
    })

    # ② AIの回答を生成して表示
    with st.chat_message("assistant"):
        with st.spinner("写真とメッセージを分析中..."):

            # Geminiに送るためのデータ箱（テキストと画像を両方入れられるリスト）
            if mode == "🧶 デザイン・編み方のアドバイス":
                system_instruction = "あなたは優しい編み物の超ベテランおばあちゃんです。画像や会話をもとに、温かい口調でアドバイスしてください。\n"
            else:
                system_instruction = "あなたは編み物の厳格なプロ講師です。画像を細かく観察し、編み目の乱れ・ほつれ・目数の狂いなどの問題点をプロの視点で的確に指摘し、修正方法を教えてください。\n"
            contents_list = [system_instruction]

            # これまでの会話の文字をぜんぶリストに追加
            for m in st.session_state.messages:
                contents_list.append(f"{m['role']}: {m['content']}")
                # もしそのメッセージに画像があれば、画像データも一緒にGeminiへ渡す箱に追加
                if "image" in m and m["image"] is not None:  # 画像がある場合
                    # ※シンプルに最新の画像または履歴内の画像を渡す処理
                    pass

            # 今回送る画像がある場合は、 contents_list に画像オブジェクトを追加する
            if img is not None:
                contents_list.append(img)

            response = client.models.generate_content(
                model="gemini-3.6-flash",
                contents=contents_list
            )
            st.write(response.text)

    # ③ AIの回答を記憶ノートに保存
    st.session_state.messages.append({
        "role": "assistant",
        "content": response.text,
        "image": None
    })
