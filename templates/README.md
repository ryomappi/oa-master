# C++ コードテンプレート

OA で書き直せるようにしておきたいコードの型を、使う前提と一緒に残す。ここにあるコードは C++17 で使える。

- [DFS](dfs.cpp)は隣接リストから始点が届く範囲を探索する。再帰版と明示スタック版を収録。探索が深くなりそうな問題では明示スタック版を使う。
- [二分探索](binary-search.cpp)は最初に条件を満たす位置を探す。[境界を探す二分探索](../patterns/binary-search-boundary.md)に使える条件と正しさの理由をまとめている。
- [標準入出力](stdio.cpp)は `main` と `solve` のひな型。コピーして `solve` を埋め、`c++ -std=c++17 -Wall -Wextra solution.cpp -o solution` でビルドし、`./solution < input.txt` で試す。

練習中の入出力やファイルは、必要に応じて Git の対象外にした `scratch/` に置ける。
