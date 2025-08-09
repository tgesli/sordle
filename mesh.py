#!/Users/tgesli/miniconda3/bin/python

# Purpose: To find the number of paths in a mesh of size r x c
def rec_paths(r, c):
    if r<c or r<0 or c<0:
       return 0

    if c==0 and r==0:
       return 1

    return rec_paths(r-1, c) + rec_paths (r, c-1)


def dp_paths(N):
    dp = [[0 for _ in range(N + 1)] for _ in range(N + 1)]
    
    # Base case: There's 1 way to be at the starting point
    dp[0][0] = 1

    for i in range(N + 1):
        for j in range(N + 1):
            # Skip the points below the diagonal
            if i > j:
                continue

            # If not in first row, add paths from below
            if i > 0:
                dp[i][j] += dp[i - 1][j]

            # If not in first column, add paths from left
            if j > 0:
                dp[i][j] += dp[i][j - 1]

    return dp[N][N]

# print the number of paths for meshes of size 1x1, 2x2, 3x3, ..., 10x10
if __name__ == "__main__":
    for i in range(1, 11):
        print(f"Size={i}, Paths={dp_paths(i)}")
    
