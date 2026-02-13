#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

/*
Naive brute-force simulation.

Representation:
- lift and cart are stacks, implemented as vectors where back() is the top.
- Input lift order is given from top to bottom: a1, a2, ..., an.
  We store it reversed so that a1 becomes lift.back() (the top).

Operations:
- C x: linearly search x in lift; if found, pop from lift to cart until x is moved.
- U k: pop up to k from cart to lift.

This is intentionally non-optimal (can be O(n) per call and O(k) per unload).
*/

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;

    vector<int> a(n);
    for (int i = 0; i < n; i++) {
        cin >> a[i];
    }

    vector<long long> w(n + 1, 0);
    for (int i = 1; i <= n; i++) {
        cin >> w[i];
    }

    vector<int> lift;
    vector<int> cart;
    lift.reserve(n);
    cart.reserve(n);

    // Store reversed so that lift.back() is the top (a1).
    for (int i = n - 1; i >= 0; i--) {
        lift.push_back(a[i]);
    }

    for (int qi = 0; qi < m; qi++) {
        char type;
        long long param;
        cin >> type >> param;

        long long movedCount = 0;
        long long movedMassSum = 0;

        if (type == 'C') {
            int x = static_cast<int>(param);

            // Naively check if x is on the lift.
            bool found = false;
            for (int id : lift) {
                if (id == x) {
                    found = true;
                    break;
                }
            }

            if (found) {
                // Move from lift to cart until x is moved (inclusive).
                while (!lift.empty()) {
                    int crate = lift.back();
                    lift.pop_back();
                    cart.push_back(crate);

                    movedCount++;
                    movedMassSum += w[crate];

                    if (crate == x) {
                        break;
                    }
                }
            }
        } else if (type == 'U') {
            long long k = param;
            long long toMove = min(k, static_cast<long long>(cart.size()));

            for (long long i = 0; i < toMove; i++) {
                int crate = cart.back();
                cart.pop_back();
                lift.push_back(crate);

                movedCount++;
                movedMassSum += w[crate];
            }
        }

        cout << movedCount << " " << movedMassSum << "\n";
    }

    return 0;
}