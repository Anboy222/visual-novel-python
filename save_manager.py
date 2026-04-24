import json
import os
import time
from config import volume

class SaveManager:
    def __init__(self, save_dir="./saves"):
        self.save_dir = save_dir
        # 创建存档目录
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

    def save_game(self, save_name, story_data):
        """保存游戏状态到存档文件，最多保留5个存档，超过则覆盖最早的"""
        # 获取当前存档列表
        save_list = self.get_save_list()
        if len(save_list) >= 5:
            # 删除最早的存档（save_list是倒序，最后一个是最早的）
            oldest_save = save_list[-1]
            oldest_path = os.path.join(self.save_dir, f"{oldest_save['name']}.json")
            if os.path.exists(oldest_path):
                os.remove(oldest_path)
        # 保存新存档
        save_path = os.path.join(self.save_dir, f"{save_name}.json")
        save_data = {
            "story": story_data,
            "volume": volume,
            "save_time": time.time()
        }
        try:
            with open(save_path, "w", encoding="utf-8") as f:
                json.dump(save_data, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"存档失败 {save_name}: {e}")
            return False

    def load_game(self, save_name):
        """从存档文件加载游戏状态"""
        save_path = os.path.join(self.save_dir, f"{save_name}.json")
        try:
            with open(save_path, "r", encoding="utf-8") as f:
                save_data = json.load(f)
            # 恢复音量设置
            if "volume" in save_data:
                volume.update(save_data["volume"])
            return save_data.get("story", {})
        except Exception as e:
            print(f"读档失败 {save_name}: {e}")
            return {}

    def get_save_list(self):
        """获取所有存档列表，按保存时间倒序"""
        save_list = []
        if os.path.exists(self.save_dir):
            for file in os.listdir(self.save_dir):
                if file.endswith(".json"):
                    save_name = os.path.splitext(file)[0]
                    save_path = os.path.join(self.save_dir, file)
                    try:
                        with open(save_path, "r", encoding="utf-8") as f:
                            save_data = json.load(f)
                            save_time = save_data.get("save_time", os.path.getmtime(save_path))
                    except Exception as e:
                        print(f"读取存档信息失败 {save_path}: {e}")
                        save_time = os.path.getmtime(save_path)
                    save_list.append({
                        "name": save_name,
                        "time": save_time
                    })
        # 按时间倒序排序
        save_list.sort(key=lambda x: x["time"], reverse=True)
        return save_list
