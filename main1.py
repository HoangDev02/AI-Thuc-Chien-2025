import requests
import json
import base64
import os


# --- Cấu hình ---
AI_API_BASE = "https://api.thucchien.ai/v1"
AI_API_KEY = "sk-MAMSfu_tq9rIRN2D1zia4Q"

# --- Đọc config từ file JSON ---
config_path = "prompt1.json"
if not os.path.exists(config_path):
    print(f"Config file {config_path} not found!")
    exit(1)

with open(config_path, "r", encoding="utf-8") as f:
    config = json.load(f)

# --- Gọi API để tạo hình ảnh ---
url = f"{AI_API_BASE}/images/generations"
headers = {"Content-Type": "application/json", "Authorization": f"Bearer {AI_API_KEY}"}

# Chuẩn bị data cơ bản
if 'prompt' in config:
    prompt = config['prompt']
elif 'image_prompt' in config:
    prompt = json.dumps(config['image_prompt'], ensure_ascii=False, indent=2)
else:
    # Create a prompt from the config, removing non-prompt keys
    prompt_data = config.copy()
    prompt_data.pop('model', None)
    prompt_data.pop('image_save_path', None)
    prompt_data.pop('input_image', None)
    prompt = json.dumps(prompt_data, ensure_ascii=False, indent=2)

data = {
    "model": config.get("model", "imagen-4"),
    "prompt": prompt,
    "n": 2, # Yêu cầu 2 ảnh
}

# Thêm hình ảnh input nếu có trong config
if "input_image" in config and config["input_image"]:
    input_image_paths = config["input_image"]
    if not isinstance(input_image_paths, list):
        input_image_paths = [input_image_paths]

    api_image_keys = ["image/generated_chat_image-nhan"]

    for i, image_path in enumerate(input_image_paths):
        if i >= len(api_image_keys):
            print(f"Warning: More than {len(api_image_keys)} images provided. Only the first {len(api_image_keys)} are used.")
            break

        if os.path.exists(image_path):
            with open(image_path, "rb") as img_file:
                img_data = base64.b64encode(img_file.read()).decode("utf-8")
                api_key = api_image_keys[i]
                data[api_key] = img_data
                print(f"Added {api_key}: {image_path}")
        else:
            print(f"Input image not found: {image_path}")


try:
    response = requests.post(url, headers=headers, data=json.dumps(data))
    response.raise_for_status()

    result = response.json()
    
    if not result.get('data'):
        print("API response did not contain any image data.")
        print(f"Full response: {result}")
    
    # --- Xử lý và lưu từng ảnh ---
    for i, image_obj in enumerate(result["data"]):
        b64_data = image_obj["b64_json"]
        image_data = base64.b64decode(b64_data)

        # Sử dụng đường dẫn từ config hoặc tạo tên file mặc định
        if "image_save_path" in config and i == 0:
            save_path = config["image_save_path"]
        else:
            save_path = f"generated_image_{i+1}.png"

        with open(save_path, "wb") as f:
            f.write(image_data)
        print(f"Image saved to {save_path}")

except requests.exceptions.RequestException as e:
    print(f"An error occurred: {e}")
    print(
        f"Response body: {response.text if 'response' in locals() else 'No response'}"
    )
except Exception as e:
    print(f"An error occurred: {e}")
    print(
        f"Response body: {response.text if 'response' in locals() else 'No response'}"
    )
