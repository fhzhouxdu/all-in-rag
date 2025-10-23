from llama_index.core.settings import Settings
Settings.llm = None
from llama_index.core import StorageContext, load_index_from_storage
from llama_index.embeddings.huggingface import HuggingFaceEmbedding  # 或你用的 embedding

# 1. 重建 StorageContext（指向保存的目录）
storage_context = StorageContext.from_defaults(persist_dir="./llamaindex_index_store")

# 2. 加载索引（必须传入与保存时相同的 embedding 模型！）
embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-zh-v1.5")
# 或 OpenAI: embed_model = OpenAIEmbedding()

index = load_index_from_storage(
    storage_context,
    embed_model=embed_model  # ⚠️ 必须一致！
)

# 2. 创建 retriever，只取最相关的 1 个 chunk
retriever = index.as_retriever(similarity_top_k=1)

# 3. 执行检索
query = "LlamaIndex 是什么？"
nodes = retriever.retrieve(query)

# 4. 提取最相关的文本（nodes[0] 就是最相关的一个）
if nodes:
    most_relevant_text = nodes[0].text
    score = nodes[0].score  # 相似度分数（越高越相关）
    print(f"相似度: {score:.4f}")
    print("最相关文本:")
    print(most_relevant_text)
else:
    print("未找到相关文本")