import os
import shutil

class MCWriter:
    def __init__(self, output_path: str, namespace: str = "luamc", template_dir: str = "luamc/templates"):
        self.output_path = output_path
        self.namespace = namespace
        self.function_path = os.path.join(output_path, "data", namespace, "function")
        self.template_dir = os.path.join(template_dir, self.namespace)

    def setup_datapack(self):
        if os.path.exists(self.output_path):
            shutil.rmtree(self.output_path)
        
        if not os.path.isdir(self.template_dir):
            raise FileNotFoundError(f"Template directory not found at: {self.template_dir}")

        shutil.copytree(self.template_dir, self.output_path)
        print(f"Datapack structure and templates copied from '{self.template_dir}' to '{self.output_path}'")

    def write_function(self, path_parts: list[str], commands: list[str]):
        file_path = os.path.join(self.function_path, *path_parts) + ".mcfunction"
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(commands))

    def process_template(self, relative_path: str, substitutions: dict):
        file_path = os.path.join(self.output_path, "data", self.namespace, relative_path)
        
        if not os.path.exists(file_path):
            print(f"Warning: Cannot find file to process at '{file_path}'")
            return

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        for key, value in substitutions.items():
            content = content.replace(f"%%{key.upper()}%%", str(value))

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)