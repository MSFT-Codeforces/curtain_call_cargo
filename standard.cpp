#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>

/**
 * @brief Node of an implicit treap representing one crate in a sequence.
 *
 * The in-order traversal corresponds to the sequence order (top to bottom).
 * Each node stores subtree aggregates and a lazy reverse flag.
 */
struct TreapNode {
    int crateId;
    long long crateWeight;
    long long subtreeSum;
    int subtreeSize;
    std::uint64_t priority;
    bool reverseFlag;
    TreapNode* left;
    TreapNode* right;
    TreapNode* parent;
};

static std::uint64_t rngSeed = static_cast<std::uint64_t>(
    std::chrono::steady_clock::now().time_since_epoch().count()
);

/**
 * @brief Generates a 64-bit pseudo-random number using splitmix64.
 *
 * @return A pseudo-random 64-bit value.
 */
static std::uint64_t nextRandomU64() {
    std::uint64_t value = (rngSeed += 0x9e3779b97f4a7c15ULL);
    value = (value ^ (value >> 30)) * 0xbf58476d1ce4e5b9ULL;
    value = (value ^ (value >> 27)) * 0x94d049bb133111ebULL;
    return value ^ (value >> 31);
}

/**
 * @brief Returns subtree size of a treap node.
 *
 * @param node Root of the subtree.
 * @return Subtree size, or 0 if node is null.
 */
static int getSubtreeSize(TreapNode* node) {
    return node ? node->subtreeSize : 0;
}

/**
 * @brief Returns subtree sum of a treap node.
 *
 * @param node Root of the subtree.
 * @return Subtree sum of weights, or 0 if node is null.
 */
static long long getSubtreeSum(TreapNode* node) {
    return node ? node->subtreeSum : 0LL;
}

/**
 * @brief Recomputes subtree aggregates (size and sum) from children.
 *
 * @param node Node to recompute.
 */
static void recompute(TreapNode* node) {
    if (!node) {
        return;
    }
    node->subtreeSize = 1 + getSubtreeSize(node->left) + getSubtreeSize(node->right);
    node->subtreeSum = node->crateWeight + getSubtreeSum(node->left) + getSubtreeSum(node->right);
}

/**
 * @brief Toggles lazy reverse flag on a subtree.
 *
 * @param node Root of the subtree to mark as reversed.
 */
static void applyReverse(TreapNode* node) {
    if (!node) {
        return;
    }
    node->reverseFlag = !node->reverseFlag;
}

/**
 * @brief Pushes lazy reverse flag down one level and fixes children order.
 *
 * @param node Node whose pending lazy flags should be propagated.
 */
static void pushLazy(TreapNode* node) {
    if (!node || !node->reverseFlag) {
        return;
    }
    node->reverseFlag = false;
    std::swap(node->left, node->right);
    if (node->left) {
        applyReverse(node->left);
    }
    if (node->right) {
        applyReverse(node->right);
    }
}

/**
 * @brief Merges two treaps where all nodes in leftTreap come before rightTreap.
 *
 * @param leftTreap Left treap root.
 * @param rightTreap Right treap root.
 * @return Root of merged treap.
 */
static TreapNode* mergeTreaps(TreapNode* leftTreap, TreapNode* rightTreap) {
    if (!leftTreap) {
        if (rightTreap) {
            rightTreap->parent = nullptr;
        }
        return rightTreap;
    }
    if (!rightTreap) {
        leftTreap->parent = nullptr;
        return leftTreap;
    }

    pushLazy(leftTreap);
    pushLazy(rightTreap);

    if (leftTreap->priority < rightTreap->priority) {
        leftTreap->right = mergeTreaps(leftTreap->right, rightTreap);
        if (leftTreap->right) {
            leftTreap->right->parent = leftTreap;
        }
        recompute(leftTreap);
        leftTreap->parent = nullptr;
        return leftTreap;
    }

    rightTreap->left = mergeTreaps(leftTreap, rightTreap->left);
    if (rightTreap->left) {
        rightTreap->left->parent = rightTreap;
    }
    recompute(rightTreap);
    rightTreap->parent = nullptr;
    return rightTreap;
}

/**
 * @brief Splits treap into (firstPart, secondPart) by first firstCount elements.
 *
 * @param root Root of treap.
 * @param firstCount Number of elements to put into firstPart.
 * @param firstPart Output root of first part.
 * @param secondPart Output root of second part.
 */
static void splitTreap(TreapNode* root, int firstCount, TreapNode*& firstPart, TreapNode*& secondPart) {
    if (!root) {
        firstPart = nullptr;
        secondPart = nullptr;
        return;
    }

    pushLazy(root);

    if (getSubtreeSize(root->left) >= firstCount) {
        splitTreap(root->left, firstCount, firstPart, root->left);
        if (root->left) {
            root->left->parent = root;
        }
        secondPart = root;
        secondPart->parent = nullptr;
        recompute(secondPart);
        return;
    }

    splitTreap(root->right, firstCount - getSubtreeSize(root->left) - 1, root->right, secondPart);
    if (root->right) {
        root->right->parent = root;
    }
    firstPart = root;
    firstPart->parent = nullptr;
    recompute(firstPart);
}

/**
 * @brief Finds the root of the treap containing the given node via parent pointers.
 *
 * @param node Any node in the treap.
 * @return Root of the treap, or null if node is null.
 */
static TreapNode* getTreapRoot(TreapNode* node) {
    while (node && node->parent) {
        node = node->parent;
    }
    return node;
}

/**
 * @brief Pushes lazy flags along the path from treap root to the given node.
 *
 * @param node Target node.
 */
static void pushPathToNode(TreapNode* node) {
    std::vector<TreapNode*> pathNodes;
    for (TreapNode* currentNode = node; currentNode; currentNode = currentNode->parent) {
        pathNodes.push_back(currentNode);
    }
    for (int pathIndex = static_cast<int>(pathNodes.size()) - 1; pathIndex >= 0; --pathIndex) {
        pushLazy(pathNodes[pathIndex]);
    }
}

/**
 * @brief Computes 1-indexed rank (position in sequence) of a node within its treap.
 *
 * @param node Node whose rank is computed.
 * @return Rank in [1..size] of the node in its treap.
 */
static int getRankInTreap(TreapNode* node) {
    pushPathToNode(node);

    int rankValue = getSubtreeSize(node->left) + 1;
    TreapNode* currentNode = node;
    while (currentNode->parent) {
        if (currentNode == currentNode->parent->right) {
            rankValue += getSubtreeSize(currentNode->parent->left) + 1;
        }
        currentNode = currentNode->parent;
    }
    return rankValue;
}

/**
 * @brief Reads input, processes commands, and prints moved count and moved mass for each command.
 *
 * @return Exit status code.
 */
int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int crateCount = 0;
    int commandCount = 0;
    std::cin >> crateCount >> commandCount;

    std::vector<int> initialLiftOrder(crateCount);
    for (int orderIndex = 0; orderIndex < crateCount; ++orderIndex) {
        std::cin >> initialLiftOrder[orderIndex];
    }

    std::vector<long long> crateWeight(crateCount + 1, 0LL);
    for (int crateId = 1; crateId <= crateCount; ++crateId) {
        std::cin >> crateWeight[crateId];
    }

    std::vector<TreapNode> nodePool(crateCount + 1);
    std::vector<TreapNode*> nodeByCrateId(crateCount + 1, nullptr);

    for (int crateId = 1; crateId <= crateCount; ++crateId) {
        TreapNode& node = nodePool[crateId];
        node.crateId = crateId;
        node.crateWeight = crateWeight[crateId];
        node.subtreeSum = crateWeight[crateId];
        node.subtreeSize = 1;
        node.priority = nextRandomU64();
        node.reverseFlag = false;
        node.left = nullptr;
        node.right = nullptr;
        node.parent = nullptr;
        nodeByCrateId[crateId] = &node;
    }

    TreapNode* liftRoot = nullptr;
    TreapNode* cartRoot = nullptr;

    // Build initial Lift order: top-to-bottom equals sequence order.
    for (int orderIndex = 0; orderIndex < crateCount; ++orderIndex) {
        int crateId = initialLiftOrder[orderIndex];
        liftRoot = mergeTreaps(liftRoot, nodeByCrateId[crateId]);
    }

    for (int commandIndex = 0; commandIndex < commandCount; ++commandIndex) {
        char commandType = '\0';
        long long commandValue = 0;
        std::cin >> commandType >> commandValue;

        if (commandType == 'C') {
            int targetCrateId = static_cast<int>(commandValue);
            TreapNode* targetNode = nodeByCrateId[targetCrateId];

            if (getTreapRoot(targetNode) != liftRoot) {
                std::cout << 0 << " " << 0 << "\n";
                continue;
            }

            int prefixCount = getRankInTreap(targetNode);

            TreapNode* movedPrefix = nullptr;
            TreapNode* liftRemainder = nullptr;
            splitTreap(liftRoot, prefixCount, movedPrefix, liftRemainder);

            long long movedMassSum = getSubtreeSum(movedPrefix);

            applyReverse(movedPrefix);
            cartRoot = mergeTreaps(movedPrefix, cartRoot);
            liftRoot = liftRemainder;

            std::cout << prefixCount << " " << movedMassSum << "\n";
        } else if (commandType == 'U') {
            int requestedCount = static_cast<int>(commandValue);
            int movableCount = std::min(requestedCount, getSubtreeSize(cartRoot));

            if (movableCount == 0) {
                std::cout << 0 << " " << 0 << "\n";
                continue;
            }

            TreapNode* movedSegment = nullptr;
            TreapNode* cartRemainder = nullptr;
            splitTreap(cartRoot, movableCount, movedSegment, cartRemainder);

            long long movedMassSum = getSubtreeSum(movedSegment);

            applyReverse(movedSegment);
            liftRoot = mergeTreaps(movedSegment, liftRoot);
            cartRoot = cartRemainder;

            std::cout << movableCount << " " << movedMassSum << "\n";
        }
    }

    return 0;
}