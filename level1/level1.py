# ===== REQUIRED CONSTANTS =====
DEVICE_RAM = 64 * 1024
HEADER_SIZE = 0
ALIGNMENT = 4
MIN_ALLOC = 4
MAX_ALLOC = 4096
BLOCK_SIZE = 64
NUM_BLOCKS = DEVICE_RAM // BLOCK_SIZE

# ===== GLOBAL MEMORY =====
ram = bytearray(DEVICE_RAM)
free_blocks = []
alloc_map = {}

# ===== INIT =====
def mem_init():
    global free_blocks, alloc_map, ram
    free_blocks = [True] * NUM_BLOCKS
    alloc_map = {}
    ram = bytearray(DEVICE_RAM)

# ===== ALLOC =====
import math

def mem_alloc(n_bytes, task_id=0):
    global free_blocks, alloc_map

    if n_bytes < MIN_ALLOC or n_bytes > MAX_ALLOC:
        return -1

    needed = math.ceil(n_bytes / BLOCK_SIZE)

    count = 0
    start_idx = -1

    for i in range(NUM_BLOCKS):
        if free_blocks[i]:
            if count == 0:
                start_idx = i
            count += 1

            if count == needed:
                for j in range(start_idx, start_idx + needed):
                    free_blocks[j] = False

                ptr = start_idx * BLOCK_SIZE
                alloc_map[ptr] = needed
                return ptr
        else:
            count = 0

    return -1

# ===== FREE =====
def mem_free(ptr):
    global free_blocks, alloc_map

    if ptr not in alloc_map:
        return False

    start_block = ptr // BLOCK_SIZE
    num_blocks = alloc_map[ptr]

    for i in range(start_block, start_block + num_blocks):
        free_blocks[i] = True

    del alloc_map[ptr]
    return True

# ===== STATS =====
def mem_stats():
    total_free_blocks = sum(free_blocks)
    total_free_bytes = total_free_blocks * BLOCK_SIZE

    return {
        "total_free_bytes": total_free_bytes
    }