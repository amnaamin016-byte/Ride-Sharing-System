from langchain_community.llms import Ollama
from functools import lru_cache
import asyncio

class LlamaConnectionPool:
    def __init__(self, pool_size: int = 3):
        self.pool_size = pool_size
        self.pool = asyncio.Queue(maxsize=pool_size)
        self.initialize_pool()
        
    def initialize_pool(self):
        for _ in range(self.pool_size):
            llm = Ollama(
                model="ollama/llama3",
                base_url="http://localhost:11434",
                temperature=0.1,
                num_predict=256,
                top_p=0.9,
                num_ctx=4096,
                num_thread=8
            )
            self.pool.put_nowait(llm)
            
    async def get_llm(self):
        return await self.pool.get()
        
    async def return_llm(self, llm):
        await self.pool.put(llm)

# Global connection pool
llm_pool = LlamaConnectionPool(pool_size=3)

@lru_cache(maxsize=1)
def get_local_llm():
    return Ollama(
        model="ollama/llama3",
        base_url="http://localhost:11434",
        temperature=0.1,
        num_predict=256,
        top_p=0.9
    )

def get_fast_llm():
    return Ollama(
        model="ollama/llama3",  # Smaller, faster model
        base_url="http://localhost:11434",
        temperature=0.1,
        num_predict=128
    )