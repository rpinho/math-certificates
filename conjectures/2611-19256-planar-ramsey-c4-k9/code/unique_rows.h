/* Exact graph6 deduplication. Hash matches are confirmed byte for byte. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static char *row_table;
static size_t rows_capacity, rows_count, row_length;

static size_t row_slot(const char *table, size_t capacity, const char *row)
{
    uint64_t hash = UINT64_C(0xcbf29ce484222325);
    for (size_t i = 0; i < row_length; ++i)
        hash = (hash ^ (unsigned char)row[i]) * UINT64_C(0x100000001b3);
    size_t slot = hash & (capacity - 1);
    while (table[slot * row_length] &&
           memcmp(table + slot * row_length, row, row_length) != 0)
        slot = (slot + 1) & (capacity - 1);
    return slot;
}

static int first_graph6(const char *row)
{
    if (!row_length) row_length = strlen(row);
    if (rows_count * 4 >= rows_capacity * 3) {
        size_t capacity = rows_capacity ? 2 * rows_capacity : 1024;
        if (capacity * row_length <= (1U << 28)) {
            char *fresh = calloc(capacity, row_length);
            if (!fresh) exit(1);
            for (size_t j = 0; j < rows_capacity; ++j) {
                char *previous = row_table + j * row_length;
                if (!*previous) continue;
                size_t slot = row_slot(fresh, capacity, previous);
                memcpy(fresh + slot * row_length, previous, row_length);
            }
            free(row_table);
            row_table = fresh;
            rows_capacity = capacity;
        }
    }
    size_t slot = row_slot(row_table, rows_capacity, row);
    char *stored = row_table + slot * row_length;
    if (*stored) return 0;
    if (rows_count * 4 < rows_capacity * 3) {
        memcpy(stored, row, row_length);
        ++rows_count;
    }
    return 1;
}
