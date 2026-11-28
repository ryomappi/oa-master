#include <vector>

// Vertices are numbered from 0 to graph.size() - 1.
// Create seen with graph.size() entries set to false.
void dfs_recursive(const std::vector<std::vector<int>>& graph, int vertex,
                   std::vector<bool>& seen) {
    if (seen[vertex]) {
        return;
    }
    seen[vertex] = true;
    for (int neighbor : graph[vertex]) {
        dfs_recursive(graph, neighbor, seen);
    }
}

// Use an explicit stack when traversal may be too deep for recursion.
void dfs_iterative(const std::vector<std::vector<int>>& graph, int start,
                   std::vector<bool>& seen) {
    if (seen[start]) {
        return;
    }
    std::vector<int> stack{start};
    seen[start] = true;
    while (!stack.empty()) {
        int vertex = stack.back();
        stack.pop_back();
        for (int neighbor : graph[vertex]) {
            if (!seen[neighbor]) {
                seen[neighbor] = true;
                stack.push_back(neighbor);
            }
        }
    }
}
