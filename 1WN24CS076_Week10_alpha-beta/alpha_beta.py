
def alpha_beta(node, alpha, beta, maximizing):

    # Check whether node is a leaf
    if isinstance(node, int):
        return node

    if maximizing:
        value = float('-inf')

        for i, child in enumerate(node):
            value = max(value, alpha_beta(child, alpha, beta, False))

            alpha = max(alpha, value)

            # Pruning condition
            if alpha >= beta:
                if i + 1 < len(node):
                    print("Pruned:", node[i+1:])
                break

        return value

    else:
        value = float('inf')

        for i, child in enumerate(node):
            value = min(value, alpha_beta(child, alpha, beta, True))

            beta = min(beta, value)

            # Pruning condition
            if alpha >= beta:
                if i + 1 < len(node):
                    print("Pruned:", node[i+1:])
                break

        return value


# Game tree with 5 levels
tree = [
    [
        [[8, 9], [10, 11]],
        [[12, 13], [14, 15]]
    ],
    [
        [[3, 4], [6, 7]],
        [[1, 2], [0, -1]]
    ]
]

# Start Alpha-Beta Pruning
result = alpha_beta(tree, float('-inf'), float('inf'), True)

print("\nOptimal value:", result)
print("chiranth kumar  AK ", "1WN24CS081")
