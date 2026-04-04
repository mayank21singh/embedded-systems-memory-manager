# ===== REQUIRED CONSTANTS =====
DEVICE_RAM = 64 * 1024   # total memory
HEADER_SIZE = 8          # 8 bytes header

MIN_ALLOC = 4
MAX_ALLOC = 4096
ALIGNMENT = 4

# ===== MEMORY =====
ram = bytearray(DEVICE_RAM)

# ===== HEADER FUNCTIONS =====
# Header format:
# [0-1] size (2 bytes)
# [2]   status (1 = free, 0 = used)
# [3]   task_id
# [4-7] checksum (4 bytes)

def write_header(ptr, size, status, task_id):
    # size → 2 bytes
    ram[ptr:ptr+2] = size.to_bytes(2, 'little')

    # status → 1 byte
    ram[ptr+2] = status

    # task_id → 1 byte
    ram[ptr+3] = task_id

    # checksum → simple calculation
    checksum = (size ^ status ^ task_id) & 0xFFFFFFFF
    ram[ptr+4:ptr+8] = checksum.to_bytes(4, 'little')


def read_header(ptr):
    size = int.from_bytes(ram[ptr:ptr+2], 'little')
    status = ram[ptr+2]
    task_id = ram[ptr+3]
    checksum = int.from_bytes(ram[ptr+4:ptr+8], 'little')

    return size, status, task_id, checksum


def check_valid(ptr):
    size, status, task_id, checksum = read_header(ptr)
    return checksum == ((size ^ status ^ task_id) & 0xFFFFFFFF)


# ===== INITIALIZE MEMORY =====
def mem_init():
    global ram
    ram = bytearray(DEVICE_RAM)

    # one big free block
    write_header(0, DEVICE_RAM - HEADER_SIZE, 1, 0)


# ===== WALK THROUGH MEMORY =====
def iter_blocks():
    ptr = 0

    while ptr < DEVICE_RAM:
        if ptr + HEADER_SIZE > DEVICE_RAM:
            break

        size, status, task_id, checksum = read_header(ptr)

        if size <= 0 or not check_valid(ptr):
            break

        yield ptr, size, status, task_id

        ptr += HEADER_SIZE + size


# ===== MEMORY ALLOCATION =====
def mem_alloc(n_bytes, task_id=0, strategy="first_fit"):

    if n_bytes < MIN_ALLOC or n_bytes > MAX_ALLOC:
        return -1

    best_ptr = -1
    best_size = None

    # search block
    for ptr, size, status, _ in iter_blocks():

        if status == 1 and size >= n_bytes:

            if strategy == "first_fit":
                best_ptr = ptr
                break

            elif strategy == "best_fit":
                if best_size is None or size < best_size:
                    best_size = size
                    best_ptr = ptr

    if best_ptr == -1:
        return -1

    size, status, _, _ = read_header(best_ptr)

    remaining = size - n_bytes

    # split block if possible
    if remaining > HEADER_SIZE:
        # used block
        write_header(best_ptr, n_bytes, 0, task_id)

        # new free block
        new_ptr = best_ptr + HEADER_SIZE + n_bytes
        write_header(new_ptr, remaining - HEADER_SIZE, 1, 0)

    else:
        # use full block
        write_header(best_ptr, size, 0, task_id)

    return best_ptr + HEADER_SIZE


# ===== MEMORY FREE =====
def mem_free(ptr):

    header_ptr = ptr - HEADER_SIZE

    if header_ptr < 0 or header_ptr >= DEVICE_RAM:
        return False

    size, status, task_id, checksum = read_header(header_ptr)

    if status == 1 or not check_valid(header_ptr):
        return False

    # mark free
    write_header(header_ptr, size, 1, 0)

    # ===== COALESCE (MERGE ADJACENT) =====
    changed = True

    while changed:
        changed = False

        for ptr, size, status, _ in iter_blocks():

            next_ptr = ptr + HEADER_SIZE + size

            if next_ptr >= DEVICE_RAM:
                continue

            next_size, next_status, _, _ = read_header(next_ptr)

            if status == 1 and next_status == 1:
                # merge both blocks
                new_size = size + HEADER_SIZE + next_size
                write_header(ptr, new_size, 1, 0)

                changed = True
                break

    return True


# ===== MEMORY STATS =====
def mem_stats():

    total_free = 0
    largest_free = 0
    fragments = 0

    for ptr, size, status, _ in iter_blocks():

        if status == 1:
            total_free += size
            fragments += 1

            if size > largest_free:
                largest_free = size

    fragmentation = 0
    if total_free > 0:
        fragmentation = 1 - (largest_free / total_free)

    return {
        "total_free_bytes": total_free,
        "largest_free_block": largest_free,
        "num_free_fragments": fragments,
        "fragmentation_ratio": fragmentation
    }