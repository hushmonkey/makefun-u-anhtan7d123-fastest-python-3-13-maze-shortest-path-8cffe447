#!/usr/bin/env python3.13
import sys
import os
from collections import deque

def solve_maze(grid: bytes, width: int, height: int, start: int, end: int) -> int:
    """Bidirectional BFS on padded byte grid. Returns distance or -1."""
    stride = width + 2
    total_size = stride * (height + 2)
    
    # Visited arrays: 0=unvisited, >0=distance from start, <0=distance from end (negated)
    visited = bytearray(total_size)
    visited[start] = 1
    visited[end] = 255  # Use 255 as marker for end-side (distance 1 from end)
    
    q_start = deque([start])
    q_end = deque([end])
    dist_start = 1
    dist_end = 1
    
    # Neighbor offsets: up, down, left, right
    offsets = (-stride, stride, -1, 1)
    
    while q_start and q_end:
        # Expand from start side (smaller queue first for efficiency)
        if len(q_start) <= len(q_end):
            for _ in range(len(q_start)):
                pos = q_start.popleft()
                d = visited[pos]
                if d == 0 or d >= 255:
                    continue
                nd = d + 1
                for off in offsets:
                    np = pos + off
                    if grid[np] != 35:  # not wall '#'
                        v = visited[np]
                        if v == 0:
                            visited[np] = nd
                            q_start.append(np)
                        elif v >= 255:
                            # Met end-side search
                            return d + (256 - v)
            dist_start += 1
        else:
            for _ in range(len(q_end)):
                pos = q_end.popleft()
                v = visited[pos]
                if v == 0 or v < 255:
                    continue
                d = 256 - v
                nd = d + 1
                nv = 256 - nd
                for off in offsets:
                    np = pos + off
                    if grid[np] != 35:
                        v2 = visited[np]
                        if v2 == 0:
                            visited[np] = nv
                            q_end.append(np)
                        elif 0 < v2 < 255:
                            return v2 + d
            dist_end += 1
    
    return -1


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    
    # Find input file
    in_files = [f for f in os.listdir(input_dir) if f.endswith('.in')]
    if not in_files:
        return
    in_file = os.path.join(input_dir, in_files[0])
    out_file = os.path.join(output_dir, in_files[0].replace('.in', '.out'))
    
    data = open(in_file, 'rb').read()
    if not data:
        open(out_file, 'w').close()
        return
    
    # Split into mazes by double newline
    mazes = data.split(b'\n\n')
    results = []
    
    for maze_bytes in mazes:
        if not maze_bytes:
            continue
        lines = maze_bytes.split(b'\n')
        if not lines or not lines[-1]:
            lines = lines[:-1]
        if not lines:
            continue
        
        height = len(lines)
        width = len(lines[0])
        stride = width + 2
        
        # Build padded grid with wall border
        grid = bytearray(b'#' * stride * (height + 2))
        start = end = -1
        
        for r, line in enumerate(lines):
            row_start = (r + 1) * stride + 1
            grid[row_start:row_start + width] = line
            s_idx = line.find(b'S')
            if s_idx >= 0:
                start = row_start + s_idx
            e_idx = line.find(b'E')
            if e_idx >= 0:
                end = row_start + e_idx
        
        if start >= 0 and end >= 0:
            dist = solve_maze(grid, width, height, start, end)
        else:
            dist = -1
        results.append(str(dist))
    
    open(out_file, 'w').write('\n'.join(results) + '\n')


if __name__ == '__main__':
    main()