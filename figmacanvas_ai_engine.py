import customtkinter as ctk
from tkinter import messagebox
import os
import platform
import json
from google import genai
from google.genai import types

# 系統字型判定
main_font_family = "Comic Sans MS"

ctk.set_appearance_mode("light")

class FigmaCanvasAIEngine(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 多巴胺視覺配色設定
        self.bg_purple = "#C69FD5"      # 粉紫背景
        self.text_yellow = "#FDFDC9"    # 奶油黃字
        self.dark_purple = "#4A2E80"    # 深紫容器
        self.macaron_green = "#BAFFC9"  # ✨ 成功渲染時的閃爍綠燈
        self.error_red = "#E74C3C"      # 錯誤紅

        self.title("FigmaCanvas AI Engine - Live GUI Sandbox 🎨")
        self.geometry("1060x650") # 黃金寬螢幕開發畫布
        self.resizable(False, False)
        self.configure(fg_color=self.bg_purple)

        # 🔑 直接植入你的 Gemini API Key
        MY_GEMINI_KEY = "YOUR_GEMINI_API_KEY_HERE"

        # 初始化 Gemini 客戶端
        try:
            self.ai_client = genai.Client(api_key=MY_GEMINI_KEY)
        except:
            self.ai_client = None

        self.title_font = ctk.CTkFont(family=main_font_family, size=18, weight="bold")
        self.body_font = ctk.CTkFont(family=main_font_family, size=13)
        self.code_font = ctk.CTkFont(family="Consolas", size=12) # 程式碼維持等寬字型

        self.setup_ui()

    def setup_ui(self):
        # 主雙欄大畫布配置
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=(15, 10))
        main_frame.grid_columnconfigure(0, weight=50) # 左欄：程式碼輸入沙盒
        main_frame.grid_columnconfigure(1, weight=50) # 右欄：實時動態渲染畫布
        main_frame.grid_rowconfigure(0, weight=1)

        # =====================================================================
        # 📝 【左欄】：程式碼編輯輸入區
        # =====================================================================
        left_column = ctk.CTkFrame(main_frame, fg_color=self.dark_purple, corner_radius=12)
        left_column.grid(row=0, column=0, padx=(0, 10), sticky="nsew")

        ctk.CTkLabel(left_column, text="💻 CustomTkinter Code Sandbox", font=self.title_font, text_color=self.text_yellow).pack(pady=(12, 2))
        
        # 程式碼原始碼輸入文字框
        self.txt_code = ctk.CTkTextbox(left_column, fg_color="#1E1E24", text_color="#A9FFB2", font=self.code_font, corner_radius=8)
        self.txt_code.pack(fill="both", expand=True, padx=15, pady=10)
        
        # 預置一個精美的馬卡龍字卡測試程式碼，方便你開箱即用
        default_code = """# 💡 請在此處自由修改你的介面代碼：
# 核心規則：請將你的元件直接 pack 或 grid 放到名為 'sandbox' 的容器中！

card = ctk.CTkFrame(sandbox, fg_color="#FFB3BA", corner_radius=12)
card.pack(fill="x", padx=20, pady=20)

title = ctk.CTkLabel(card, text="Test Code.", font=ctk.CTkFont(size=16, weight="bold"), text_color="#4A2E80")
title.pack(anchor="w", padx=15, pady=(15, 5))

content = ctk.CTkLabel(card, text="當你在下方盲打 /render 時，這張卡片會在右側即時重新編譯並刷新亮出！  ", font=ctk.CTkFont(size=13), text_color="#1A1A24", wraplength=400, justify="left")
content.pack(anchor="w", padx=15, pady=(0, 15))
"""
        self.txt_code.insert("1.0", default_code)

        # =====================================================================
        # 🎨 【右欄】：實時動態渲染畫布
        # =====================================================================
        self.right_column = ctk.CTkFrame(main_frame, fg_color="#361B66", corner_radius=12)
        self.right_column.grid(row=0, column=1, padx=(10, 0), sticky="nsew")

        ctk.CTkLabel(self.right_column, text="🎨 Real-Time Render Canvas", font=self.title_font, text_color=self.text_yellow).pack(pady=(12, 2))

        # 核心：這就是動態實時渲染的實體容器 sandbox
        self.sandbox_container = ctk.CTkFrame(self.right_column, fg_color="transparent")
        self.sandbox_container.pack(fill="both", expand=True, padx=15, pady=15)
        
        self.lbl_render_tips = ctk.CTkLabel(self.sandbox_container, text="渲染畫布就緒 🎮\n在下方盲打指令啟動實時渲染。", font=self.body_font, text_color="gray")
        self.lbl_render_tips.pack(expand=True)

        # =====================================================================
        # ⌨️ 【底部】：極客盲打核心命令列
        # =====================================================================
        self.ent_cmd = ctk.CTkEntry(
            self, 
            placeholder_text=" ⚡ 盲打指令：輸入 /render 進行動態刷新 | 輸入 /theme macaron 自動優化配色... ", 
            font=self.body_font,
            fg_color=self.dark_purple, 
            text_color=self.text_yellow,
            placeholder_text_color="gray",
            height=40,
            corner_radius=8
        )
        self.ent_cmd.pack(fill="x", padx=20, pady=(10, 15))
        self.ent_cmd.bind("<Return>", self.parse_engine_command)

    # --- ⌨️ 核心盲打指令解析分配器 ---
    def parse_engine_command(self, event):
        raw_cmd = self.ent_cmd.get().strip()
        self.ent_cmd.delete(0, "end")

        if not raw_cmd: return

        # 指令一：實時熱渲染 /render
        if raw_cmd.lower() == "/render":
            self.execute_live_render()
            return

        # 指令二：AI 智慧馬卡龍重構 /theme macaron
        if raw_cmd.lower() == "/theme macaron":
            self.trigger_ai_theme_reconstruct()
            return

        self.flash_ui_status(self.error_red, " 未知指令！請使用 /render 或 /theme macaron ")

    # --- 🛠️ 黑魔法：Python exec() 本地熱渲染流水線 ---
    def execute_live_render(self):
        # 1. 徹底清空右側畫布上一次渲染的所有殘留舊元件
        for widget in self.sandbox_container.winfo_children():
            widget.destroy()

        # 获取左側最新的代碼
        code_to_compile = self.txt_code.get("1.0", "end").strip()
        
        # 2. 建立動態執行上下文：把本地的 ctk 和變數注入給 exec()
        # 這樣一來，左側寫的代碼只要呼叫 'sandbox'，就會精準指向右側的 self.sandbox_container
        exec_globals = {
            "ctk": ctk,
            "sandbox": self.sandbox_container
        }

        try:
            # ✨ 執行底層熱編譯魔法！
            exec(code_to_compile, exec_globals)
            
            # 渲染成功，邊框高亮閃爍馬卡龍綠燈
            self.flash_ui_status(self.macaron_green, " 實時渲染成功！Canvas 已刷新 🎉 ", text_color=self.dark_purple)

        except Exception as runtime_error:
            # 💡 自動化防護機制：如果程式碼有錯，不閃退，而是交給 AI 介入或是直接噴出錯行
            error_msg = f" ❌ 語法出錯: {str(runtime_error)}"
            
            # 在右側畫布直接用大紅字呈現錯誤報告，體驗極好
            lbl_error = ctk.CTkLabel(
                self.sandbox_container, 
                text=f"💥 程式碼編譯失敗！\n\n錯誤訊息：{str(runtime_error)}\n\n💡 小提示：可以試著用 AI 功能修復它。",
                font=self.body_font, text_color=self.error_red, justify="left"
            )
            lbl_error.pack(expand=True)
            self.flash_ui_status(self.error_red, error_msg)

    # --- 🤖 Gemini AI 智慧代碼優化與配色重構 ---
    def trigger_ai_theme_reconstruct(self):
        current_code = self.txt_code.get("1.0", "end").strip()
        
        if not self.ai_client:
            self.flash_ui_status(self.error_red, " ❌ Gemini API Key 未正確植入！ ")
            return

        self.ent_cmd.configure(state="disabled", placeholder_text=" Gemini Engine Reconstructing UI Theme... ⏳ ")
        self.update()

        try:
            # 讓 Gemini 當你的前端設計大師，重構所有十六進位制顏色與字型間距
            response = self.ai_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=[
                    """你是一位精通 CustomTkinter UI 設計的資深前端工程師，擁有極高的多巴胺馬卡龍色系美感。
                    請閱讀以下這段 CustomTkinter 程式碼，在不破壞原本按鈕、標籤等元件邏輯的前提下，將程式碼中的 fg_color, text_color 等十六進位制顏色，替換成最精美好看的馬卡龍撞色組合 (例如櫻花粉 #FFB3BA, 天空藍 #BAE1FF, 奶油黃 #FDFDC9, 薄荷綠 #BAFFC9, 深紫 #4A2E80)。
                    請注意：
                    1. 如果代碼內有 Label 標題，請自動在其 text 的字串最後面加上兩個空白 "  "，防止特定字型剪裁切邊。
                    2. 請直接輸出修改後的純 Python 程式碼，絕對不要包含任何 Markdown 的 ```python 語法外框，也不要有任何閒聊。""",
                    current_code
                ],
                config=types.GenerateContentConfig(temperature=0.3)
            )

            optimized_code = response.text.strip()
            
            # 清空左側並把 AI 優化後的全新高顏值代碼寫回去
            self.txt_code.delete("1.0", "end")
            self.txt_code.insert("1.0", optimized_code)
            
            # 自動觸發一次熱渲染，讓右側直接亮出新配色
            self.execute_live_render()
            self.flash_ui_status(self.macaron_green, " AI 色調重構成功！馬卡龍套裝已全面上線！🎨 ", text_color=self.dark_purple)

        except Exception as e:
            self.flash_ui_status(self.error_red, f" 💥 AI 優化失敗：{str(e)[:25]} ")
        finally:
            self.ent_cmd.configure(state="normal", placeholder_text=" ⚡ 盲打指令：輸入 /render 進行動態刷新 | 輸入 /theme macaron 自動優化配色... ")
            self.ent_cmd.focus()

    # --- 🎨 馬卡龍狀態即時閃爍反饋技術 ---
    def flash_ui_status(self, bg_color, placeholder_msg, text_color="#FDFDC9"):
        self.ent_cmd.configure(fg_color=bg_color, text_color=text_color, placeholder_text=placeholder_msg)
        self.update()
        self.after(2200, self.reset_entry_theme)

    def reset_entry_theme(self):
        self.ent_cmd.configure(fg_color=self.dark_purple, text_color=self.text_yellow, placeholder_text=" ⚡ 盲打指令：輸入 /render 進行動態刷新 | 輸入 /theme macaron 自動優化配色... ")


if __name__ == "__main__":
    app = FigmaCanvasAIEngine()
    app.mainloop()