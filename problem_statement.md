**Curtain Call Cargo**

Time Limit: **2 seconds**

Memory Limit: **32 MB**

There are $n$ crates labeled $1$ to $n$. Crate $i$ has mass $w_i$.

You have two vertical LIFO containers (stacks):

- **Lift**: you can only take from the top.
- **Cart**: also a stack.

Initially, the cart is empty, and all crates are on the lift in a known order from top to bottom:
$$
a_1, a_2, \dots, a_n
$$
where $(a_1,\dots,a_n)$ is a permutation of $1..n$.

You must process $m$ commands of the following types:

- **`C x` (call)**:  
  If crate $x$ is currently on the lift, remove crate $x$ and all crates above it from the lift (from top to bottom), and place them onto the top of the cart one by one.  
  If crate $x$ is not on the lift (i.e., it is already on the cart), do nothing.

- **`U k` (unload)**:  
  Take up to $k$ crates from the top of the cart and place them onto the top of the lift one by one.  
  If the cart has fewer than $k$ crates, unload all of them.

For each command, output:

1. the number of moved crates
2. the total mass of moved crates

Note: Moving crates one-by-one from one stack to another reverses their order.

**Input Format:-**

The first line contains two integers $n$ and $m$ ($1 \le n,m \le 2 \cdot 10^5$).  
The second line contains $n$ integers $a_1,\dots,a_n$ describing the lift order from top to bottom (a permutation of $1..n$).  
The third line contains $n$ integers $w_1,\dots,w_n$ ($1 \le w_i \le 10^9$) describing crate masses.  
The next $m$ lines each contain one command:

- `C x` where $1 \le x \le n$, or
- `U k` where $0 \le k \le 2 \cdot 10^5$.

**Output Format:-**

Print $m$ lines. Each line should contain:
```
moved_count moved_mass_sum
```

**Constraints:-**

- $1 \le n,m \le 2 \cdot 10^5$
- $(a_1,\dots,a_n)$ is a permutation of $1..n$
- $1 \le w_i \le 10^9$
- $0 \le k \le 2 \cdot 10^5$
- $1 \le x \le n$
**Examples:-**
 - **Input:**
```
7 10
4 1 7 3 6 2 5
9 1 8 2 7 3 6
C 3
C 6
U 3
C 1
U 1
U 10
C 5
U 2
C 2
U 0
```

 - **Output:**
```
4 25
1 3
3 17
0 0
1 9
1 2
7 36
2 8
1 1
0 0
```

 - **Input:**
```
2 5
1 2
100 200
U 1
C 1
U 5
U 1
C 2
```

 - **Output:**
```
0 0
1 100
1 100
0 0
2 300
```

**Note:-**

In the first example, the lift initially (top \(\rightarrow\) bottom) is \(4,1,7,3,6,2,5\) with masses \(w_1..w_7 = 9,1,8,2,7,3,6\), and the cart is empty.
1. Command "C 3": crate \(3\) is on the lift; move \(4,1,7,3\) to the cart (order reverses), so moved count \(=4\) and moved mass \(=w_4+w_1+w_7+w_3=9+1+6+2=25\).
2. Command "C 6": crate \(6\) is now on top of the lift; move only \(6\), so output \(1\) and \(w_6=3\).
3. Command "U 3": unload the top \(3\) crates from the cart back to the lift; this moves \(6,3,7\), so output \(3\) and \(w_6+w_3+w_7=3+2+6=17\).
4. Command "C 1": crate \(1\) is not on the lift (it is in the cart), so nothing moves and the output is \(0\ 0\).
5. Command "U 1": unload one crate from the cart; this moves crate \(4\), so output \(1\) and \(w_4=9\).
6. Command "U 10": the cart has only one crate left, so unload just that crate (crate \(1\)); output \(1\) and \(w_1=2\).
7. Command "C 5": crate \(5\) is at the bottom of the lift, so all \(7\) crates on the lift are moved; total mass is \(\sum_{i=1}^{7} w_i = 9+1+8+2+7+3+6=36\).
8. Command "U 2": unload the top \(2\) crates from the cart; this moves crates \(5\) and \(2\), so output \(2\) and \(w_5+w_2=7+1=8\).
9. Command "C 2": crate \(2\) is on top of the lift; move only \(2\), so output \(1\) and \(w_2=1\).
10. Command "U 0": unloading \(0\) crates always moves nothing, so output \(0\ 0\).

In the first example, observe that whenever several crates are transferred "one by one", the block’s order is reversed on the destination stack, which is why later "U" commands may bring back crates in a different order than they originally appeared on the lift.

In the first example, also note that "C x" does nothing if crate \(x\) is already on the cart (as in "C 1"), and "U k" unloads only the available number of crates if the cart has fewer than \(k\) crates (as in "U 10").

In the second example, the lift starts as \(1,2\) and the cart is empty.
1. Command "U 1": the cart is empty, so output \(0\ 0\).
2. Command "C 1": move crate \(1\) from lift to cart; output \(1\) and \(w_1=100\).
3. Command "U 5": the cart has only one crate, so unload that one crate back; output \(1\) and \(100\).
4. Command "U 1": the cart is empty again, so output \(0\ 0\).
5. Command "C 2": crate \(2\) is at the bottom of the lift, so both crates move; output \(2\) and \(w_1+w_2=100+200=300\).