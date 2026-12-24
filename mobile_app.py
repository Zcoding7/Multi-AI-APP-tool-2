```python
import base64
import flet as ft
from groq_vision import explain_image, is_safe

def main(page: ft.Page):
    page.title = "Snap & Explain"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO

    selected_bytes = {"data": None}

    api_key_input = ft.TextField(
        label="Groq API Key",
        password=True,
        can_reveal_password=True,
        expand=True
    )

    image_preview = ft.Image(
        src_base64="",
        width=260,
        height=260,
        fit=ft.ImageFit.CONTAIN,
        visible=False
    )

    status_text = ft.Text("No photo selected.", size=13, color=ft.Colors.GREY_400)
    question_input = ft.TextField(label="Ask a question about the photo", multiline=True, min_lines=2)
    answer_output = ft.Text("Your explanation will appear here...", selectable=True, color=ft.Colors.CYAN_200)

    def on_file_picked(e: ft.FilePickerResultEvent):
        if e.files:
            file_path = e.files[0].path
            with open(file_path, "rb") as f:
                raw = f.read()
            selected_bytes["data"] = raw
            image_preview.src_base64 = base64.b64encode(raw).decode("utf-8")
            image_preview.visible = True
            status_text.value = f"Selected: {e.files[0].name}"
            page.update()

    file_picker = ft.FilePicker(on_result=on_file_picked)
    page.overlay.append(file_picker)

    pick_btn = ft.ElevatedButton(
        "Choose Photo",
        icon=ft.Icons.PHOTO_CAMERA,
        on_click=lambda _: file_picker.pick_files(allow_multiple=False, allowed_extensions=["png", "jpg", "jpeg"])
    )

    def run_explain(e):
        if not selected_bytes["data"]:
            answer_output.value = "Please select a photo first."
            page.update()
            return
        q = question_input.value.strip()
        if not q:
            answer_output.value = "Please type a question first."
            page.update()
            return

        explain_btn.disabled = True
        answer_output.value = "Checking safety and analyzing photo..."
        page.update()

        key = api_key_input.value.strip()
        ok, reason = is_safe(q, custom_key=key)
        if not ok:
            answer_output.value = f"Blocked by safety check: {reason}"
        else:
            ans, err = explain_image(selected_bytes["data"], q, custom_key=key)
            answer_output.value = err if err else ans

        explain_btn.disabled = False
        page.update()

    explain_btn = ft.FilledButton("Explain Photo", icon=ft.Icons.AUTO_AWESOME, on_click=run_explain)

    page.add(
        ft.Text("📸 Snap & Explain", size=24, weight=ft.FontWeight.BOLD),
        api_key_input,
        pick_btn,
        status_text,
        image_preview,
        question_input,
        explain_btn,
        ft.Divider(),
        ft.Container(answer_output, padding=12, bgcolor=ft.Colors.SURFACE_VARIANT, border_radius=8)
    )

ft.app(target=main)

3. Paste This Into .github/workflows/main.yml (Builds .exe, .apk, .ipa)

yaml
name: Build Windows, Android & iOS Releases

on:
  push:
    tags:
      - 'v*'
  workflow_dispatch:
    inputs:
      tag_name:
        description: 'Release tag (e.g., v1.0.0)'
        required: true
        default: 'v1.0.0'

permissions:
  contents: write

jobs:
  build-windows:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Create Windows Launcher
        shell: pwsh
        run: |
          $code = @(
            "import sys, os",
            "def resolve_path(p): return os.path.join(getattr(sys, '_MEIPASS', os.path.dirname(__file__)), p)",
            "if __name__ == '__main__':",
            "    sys.argv = ['streamlit', 'run', resolve_path('app.py'), '--global.developmentMode=false']",
            "    from streamlit.web import cli as stcli",
            "    sys.exit(stcli.main())"
          )
          $code | Set-Content -Path run_desktop.py -Encoding UTF8

      - name: Install and Build EXE
        run: |
          pip install -r requirements.txt pyinstaller
          pyinstaller --onefile --name SnapAndExplain-Windows --add-data "app.py;." --add-data "groq_vision.py;." --collect-all streamlit --collect-all openai --collect-all PIL --copy-metadata streamlit run_desktop.py

      - name: Upload EXE
        uses: softprops/action-gh-release@v2
        with:
          tag_name: ${{ github.event.inputs.tag_name || github.ref_name }}
          files: dist/*.exe
          fail_on_unmatched_files: true
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}

  build-android:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - uses: actions/setup-java@v4
        with:
          distribution: 'temurin'
          java-version: '17'

      - name: Prepare Flet Project
        run: |
          mkdir -p mobile_build/src
          cp mobile_app.py mobile_build/main.py
          cp mobile_app.py mobile_build/src/main.py
          cp groq_vision.py mobile_build/groq_vision.py
          cp groq_vision.py mobile_build/src/groq_vision.py
          printf '[project]\nname = "snap-and-explain"\nversion = "1.0.0"\ndependencies = ["flet", "openai", "pillow"]\n' > mobile_build/pyproject.toml

      - name: Build Android APK
        working-directory: mobile_build
        run: |
          pip install "flet[all]"
          set +o pipefail
          yes | flet build apk --module-name main --output ./out
          ls -lh ./out/*.apk

      - name: Upload APK
        uses: softprops/action-gh-release@v2
        with:
          tag_name: ${{ github.event.inputs.tag_name || github.ref_name }}
          files: mobile_build/out/*.apk
          fail_on_unmatched_files: true
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}

  build-ios:
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Prepare Flet Project
        run: |
          mkdir -p mobile_build/src
          cp mobile_app.py mobile_build/main.py
          cp mobile_app.py mobile_build/src/main.py
          cp groq_vision.py mobile_build/groq_vision.py
          cp groq_vision.py mobile_build/src/groq_vision.py
          printf '[project]\nname = "snap-and-explain"\nversion = "1.0.0"\ndependencies = ["flet", "openai", "pillow"]\n' > mobile_build/pyproject.toml

      - name: Build Unsigned iOS IPA
        working-directory: mobile_build
        run: |
          pip install "flet[all]"
          set +o pipefail
          yes | flet build ipa --module-name main --output ./out || true
          mkdir -p ./out Payload
          APP_PATH=$(find build -name "*.app" -type d | head -n 1)
          if [ -n "$APP_PATH" ]; then
            cp -R "$APP_PATH" Payload/
            zip -qr ./out/SnapAndExplain-iOS.ipa Payload
          fi
          ls -lh ./out/*.ipa

      - name: Upload IPA
        uses: softprops/action-gh-release@v2
        with:
          tag_name: ${{ github.event.inputs.tag_name || github.ref_name }}
          files: mobile_build/out/*.ipa
          fail_on_unmatched_files: true
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
