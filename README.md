# inverted-index

一个不依赖外部库的最小可用倒排索引实现，使用 Python 标准库。

## 用法

```python
from inverted_index import InvertedIndex

index = InvertedIndex()

index.add(1, "Hello, World!")
index.add(2, "hello hello world python")

print(index.search("hello"))                # [1, 2]
print(index.search_and("hello", "python"))  # [2]

index.delete(1)
print(index.search("hello"))                # [2]
```

## 行为

- `add(doc_id, text)`: 按 `re.split(r'[^a-zA-Z0-9]+', text)` 分词，统一小写后写入索引。
- 重复添加同一个 `doc_id` 视作覆盖，会先移除旧文档在倒排表里的记录，再写入新文本。
- `search(term)`: 返回包含该 term 的全部未删除 `doc_id`，升序。
- `search_and(term1, term2)`: 对两个 term 的 posting list 做双指针交集，返回未删除 `doc_id`，升序。
- `delete(doc_id)`: tombstone 软删，只标记删除，不立即清理倒排表；后续查询会跳过该 `doc_id`。

## 运行测试

```bash
python3 -m unittest
```

## 简答

### 1. AND 查询走交集 vs 遍历全部文档，复杂度差多少？

设两个 term 的 posting list 长度分别是 `p` 和 `q`，文档总数是 `N`。

- 走 posting list 双指针交集: `O(p + q)`。
- 遍历全部文档再判断是否同时包含两个 term: `O(N)`，如果每个文档还要做 term 查找，实际还会叠加每篇文档的判断成本。

通常 `p + q` 远小于 `N`，尤其是 term 比较稀疏时，posting list 交集会明显更快。

### 2. 三个核心方法 (`add` / `search` / `search_and`) 的时间复杂度？

设输入文本分词后 token 数为 `T`，去重后的 term 数为 `U`，某个 term 的 posting list 长度为 `P`，两个 AND term 的 posting list 长度分别为 `P1` 和 `P2`。

- `add`: 分词 `O(T)`；覆盖旧文档时，从旧 term 的 posting list 中移除 `doc_id`；写入新 term 时向有序 list 插入。当前实现使用 Python list，因此单个 term 最坏插入/删除是 `O(P)`，总计约为 `O(T + sum(P_old) + sum(P_new))`。如果 posting list 换成跳表、平衡树或分段结构，可以把更新成本优化。
- `search`: 读取 posting list 并过滤 tombstone，复杂度 `O(P)`，结果天然升序。
- `search_and`: 双指针扫描两个有序 posting list，并过滤 tombstone，复杂度 `O(P1 + P2)`，没有遍历全部文档。

### 3. ES 的 segment merge 解决什么问题？tombstone 在 merge 时起什么作用？

Elasticsearch/Lucene 的索引由多个不可变 segment 组成。新增和更新通常会产生新 segment，删除通常先写 tombstone 删除标记，而不是立刻改旧 segment。

segment merge 会把多个小 segment 合并成更大的 segment，主要解决这些问题：

- 减少 segment 数量，降低查询时需要同时搜索多个 segment 的开销。
- 清理被删除或被旧版本替代的文档，回收磁盘空间。
- 重新组织索引数据，让 posting list、存储字段等结构更紧凑。

tombstone 在 merge 时告诉系统哪些文档已经逻辑删除。merge 生成新 segment 时会跳过这些被标记删除的文档，因此旧 segment 里的无效记录可以随着旧 segment 被丢弃而真正清理掉。
