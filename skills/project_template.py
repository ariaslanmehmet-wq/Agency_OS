"""
Agency OS V3.0 — Proje Şablonu Kurma Skill'i
===============================================
Expo, Next.js, Flutter vb. proje şablonlarını kurar.
Engineer ajanı tarafından kullanılır.
"""

import subprocess
from crewai.tools import tool


@tool("Setup Project Template")
def setup_project_template(template_type: str, project_name: str) -> str:
    """
    Proje türüne göre doğru framework şablonunu kurar.
    Kullanım:
        template_type: 'expo-blank', 'expo-typescript', 'expo-tabs',
                       'react-native-bare', 'nextjs', 'flutter'
        project_name: Proje klasörünün adı (boşluk olmadan)
    """
    templates = {
        "expo-blank": {
            "command": f"npx -y create-expo-app@latest {project_name} --template blank",
            "description": "Basit Expo uygulaması (JavaScript)",
            "post_install": None
        },
        "expo-typescript": {
            "command": f"npx -y create-expo-app@latest {project_name} --template blank-typescript",
            "description": "TypeScript Expo uygulaması",
            "post_install": None
        },
        "expo-tabs": {
            "command": f"npx -y create-expo-app@latest {project_name} --template tabs",
            "description": "Tab navigasyonlu Expo uygulaması",
            "post_install": None
        },
        "react-native-bare": {
            "command": f"npx -y @react-native-community/cli@latest init {project_name}",
            "description": "React Native Bare Workflow",
            "post_install": f"cd {project_name} && npm install"
        },
        "nextjs": {
            "command": f"npx -y create-next-app@latest {project_name} --ts --eslint --app --src-dir --use-npm --no-tailwind --import-alias '@/*'",
            "description": "Next.js web uygulaması",
            "post_install": None
        },
        "flutter": {
            "command": f"flutter create {project_name}",
            "description": "Flutter mobil uygulama (Dart)",
            "post_install": None
        }
    }

    if template_type not in templates:
        available = ", ".join(templates.keys())
        return f"Hata: '{template_type}' geçersiz şablon. Geçerli: {available}"

    template = templates[template_type]

    try:
        print(f"\n🚀 [{template['description']}] şablonu kuruluyor: {project_name}...")

        result = subprocess.run(
            template["command"],
            shell=True,
            capture_output=True,
            text=True,
            timeout=180
        )

        if result.returncode != 0:
            error_output = result.stderr or result.stdout
            return f"Hata: Şablon kurulumu başarısız.\nKomut: {template['command']}\nHata: {error_output[:500]}"

        if template.get("post_install"):
            print(f"📦 Post-install adımları çalıştırılıyor...")
            subprocess.run(template["post_install"], shell=True, capture_output=True, text=True, timeout=120)

        return (
            f"✅ Başarılı: '{project_name}' projesi '{template['description']}' şablonuyla oluşturuldu.\n"
            f"   Komut: {template['command']}\n"
            f"   Çıktı: {result.stdout[:300]}"
        )

    except subprocess.TimeoutExpired:
        return "Hata: Şablon kurulumu zaman aşımına uğradı (180sn)."
    except Exception as e:
        return f"Hata: Şablon kurulumu hatası. Detay: {str(e)}"
