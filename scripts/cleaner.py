# scripts/cleaner.py
import json
import os
from typing import List, Dict

class DataCleaner:
    """医疗数据清洗器"""
    
    def split_long_content(self, content: str, max_length: 400) -> List[str]:
        """将长内容分段"""
        if len(content) <= max_length:
            return [content]
        
        chunks = []
        # 按句子分割
        sentences = content.replace('。', '。\n').replace('！', '！\n').replace('？', '？\n').split('\n')
        
        current_chunk = ""
        for sentence in sentences:
            if len(current_chunk) + len(sentence) <= max_length:
                current_chunk += sentence
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def clean_batch(self, input_file: str, output_file: str) -> List[Dict]:
        """批量清洗数据"""
        print(f"🧹 开始清洗数据：{input_file}")
        
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        cleaned_data = []
        
        for i, item in enumerate(data, 1):
            content = item.get('content', '')
            
            # 分段处理
            chunks = self.split_long_content(content, max_length=400)
            
            for j, chunk in enumerate(chunks):
                cleaned_item = {
                    'topic': item.get('topic', '未知'),
                    'content': chunk,
                    'source': item.get('source', '未知'),
                    'chunk_index': j + 1,
                    'total_chunks': len(chunks)
                }
                cleaned_data.append(cleaned_item)
            
            print(f"[{i}/{len(data)}] {item.get('topic', '未知')} → {len(chunks)} 段")
        
        # 保存
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(cleaned_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n📦 清洗完成！共 {len(cleaned_data)} 条数据")
        print(f"💾 已保存到：{output_file}")
        
        return cleaned_data

if __name__ == "__main__":
    input_path = os.path.join(os.path.dirname(__file__), "..", "data", "crawled_medical.json")
    output_path = os.path.join(os.path.dirname(__file__), "..", "data", "cleaned_medical.json")
    
    cleaner = DataCleaner()
    cleaner.clean_batch(input_path, output_path)