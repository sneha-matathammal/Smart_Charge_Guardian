
CHARGE_LIMIT = 80

# Simulated battery percentages
test_values = [39, 55, 70, 79, 80, 85, 100]

for percentage in test_values:

    print(f"Battery Percentage: {percentage}%")

    if percentage >= CHARGE_LIMIT:
        print("Charging Completed!")
        print("Alert condition triggered.")
        break

    else:
        print("Continue Monitoring...")

    print("-------------------------")
