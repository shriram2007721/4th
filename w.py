import unittest
import threading


class InventoryManagement:

    def __init__(self):

        self.warehouses = {
            "Warehouse A": {
                "Laptop": 50,
                "Mouse": 20
            },

            "Warehouse B": {
                "Laptop": 30,
                "Mouse": 15
            },

            "Warehouse C": {
                "Laptop": 20,
                "Mouse": 10
            }
        }

        self.reorder_threshold = 10
        self.lock = threading.Lock()

    # Get stock
    def get_stock(self, warehouse, product):

        if warehouse not in self.warehouses:
            return -1

        return self.warehouses[warehouse].get(product, 0)

    # Remove stock
    def remove_product(self, warehouse, product, quantity):

        if warehouse not in self.warehouses:
            return "Invalid warehouse"

        if product not in self.warehouses[warehouse]:
            return "Invalid product"

        if quantity < 0:
            return "Invalid quantity"

        if self.warehouses[warehouse][product] < quantity:
            return "Insufficient inventory"

        self.warehouses[warehouse][product] -= quantity

        return "Product removed successfully"

    # Transfer stock
    def transfer_stock(
            self,
            source,
            destination,
            product,
            quantity):

        if source not in self.warehouses:
            return "Invalid warehouse"

        if destination not in self.warehouses:
            return "Invalid warehouse"

        if product not in self.warehouses[source]:
            return "Invalid product"

        if quantity <= 0:
            return "Invalid quantity"

        with self.lock:

            if self.warehouses[source][product] < quantity:
                return "Insufficient inventory"

            self.warehouses[source][product] -= quantity

            if product not in self.warehouses[destination]:
                self.warehouses[destination][product] = 0

            self.warehouses[destination][product] += quantity

        return "Stock transferred successfully"

    # Automatic warehouse selection
    def select_warehouse(self, product, quantity):

        for warehouse in self.warehouses:

            stock = self.warehouses[warehouse].get(
                product,
                0
            )

            if stock >= quantity:
                return warehouse

        return None

    # Fulfill order
    def fulfill_order(self, product, quantity):

        if quantity <= 0:
            return "Invalid quantity"

        with self.lock:

            warehouse = self.select_warehouse(
                product,
                quantity
            )

            if warehouse is None:
                return "Insufficient inventory"

            self.warehouses[warehouse][product] -= quantity

            return "Order fulfilled from " + warehouse

    # Reorder
    def reorder(self, warehouse, product, quantity):

        if quantity <= 0:
            return "Invalid quantity"

        if warehouse not in self.warehouses:
            return "Invalid warehouse"

        if product not in self.warehouses[warehouse]:
            self.warehouses[warehouse][product] = 0

        self.warehouses[warehouse][product] += quantity

        return "Stock reordered successfully"

    # Low stock detection
    def low_stock(self):

        result = []

        for warehouse in self.warehouses:

            for product, quantity in self.warehouses[warehouse].items():

                if quantity <= self.reorder_threshold:

                    result.append(
                        (warehouse, product)
                    )

        return result


class InventoryQA(unittest.TestCase):

    def setUp(self):

        self.inventory = InventoryManagement()

    # 1. Stock Availability
    def test_stock_availability(self):

        stock = self.inventory.get_stock(
            "Warehouse A",
            "Laptop"
        )

        self.assertEqual(
            stock,
            50
        )

    # 2. Insufficient Inventory
    def test_insufficient_inventory(self):

        result = self.inventory.fulfill_order(
            "Laptop",
            200
        )

        self.assertEqual(
            result,
            "Insufficient inventory"
        )

    # 3. Warehouse Transfer
    def test_warehouse_transfer(self):

        result = self.inventory.transfer_stock(
            "Warehouse A",
            "Warehouse B",
            "Laptop",
            10
        )

        self.assertEqual(
            result,
            "Stock transferred successfully"
        )

        self.assertEqual(
            self.inventory.get_stock(
                "Warehouse A",
                "Laptop"
            ),
            40
        )

        self.assertEqual(
            self.inventory.get_stock(
                "Warehouse B",
                "Laptop"
            ),
            40
        )

    # 4. Concurrent Orders
    def test_concurrent_orders(self):

        results = []

        def order():

            result = self.inventory.fulfill_order(
                "Laptop",
                5
            )

            results.append(result)

        threads = []

        for i in range(5):

            thread = threading.Thread(
                target=order
            )

            threads.append(thread)

        for thread in threads:
            thread.start()

        for thread in threads:
            thread.join()

        self.assertEqual(
            len(results),
            5
        )

    # 5. Reorder Threshold
    def test_reorder_threshold(self):

        self.inventory.remove_product(
            "Warehouse A",
            "Laptop",
            40
        )

        low_stock = self.inventory.low_stock()

        self.assertIn(
            ("Warehouse A", "Laptop"),
            low_stock
        )

    # 6. Invalid Product
    def test_invalid_product(self):

        result = self.inventory.remove_product(
            "Warehouse A",
            "Mobile",
            5
        )

        self.assertEqual(
            result,
            "Invalid product"
        )

    # 7. Negative Inventory
    def test_negative_inventory(self):

        result = self.inventory.remove_product(
            "Warehouse A",
            "Laptop",
            100
        )

        self.assertEqual(
            result,
            "Insufficient inventory"
        )

        stock = self.inventory.get_stock(
            "Warehouse A",
            "Laptop"
        )

        self.assertGreaterEqual(
            stock,
            0
        )

    # 8. Multiple Warehouses
    def test_multiple_warehouses(self):

        warehouse = self.inventory.select_warehouse(
            "Laptop",
            25
        )

        self.assertIn(
            warehouse,
            [
                "Warehouse A",
                "Warehouse B",
                "Warehouse C"
            ]
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )
