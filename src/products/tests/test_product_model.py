from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from btw_app.utils import log_execution
from products.models import Category, Product, Tag


class ProductTestCase(TestCase):

    @classmethod
    def setUpTestData(self):
        self.test_category = Category.objects.create(name="Test Category", slug="test-category")
        self.test_product_name = "Test Product"
        self.test_product_description = "This is a test product description."
        self.test_product_price = Decimal("19.99")

    @log_execution
    def test_successful_product_creation(self):
        # Test the creation of a product
        product = Product.objects.create(
            name=self.test_product_name,
            description=self.test_product_description,
            price=self.test_product_price,
            category=self.test_category,
        )
        product.full_clean()
        self.assertEqual(Product.objects.count(), 1)
        # load the product from the database again;
        # get() returns a Product, first() would return Product | None
        saved_product: Product = Product.objects.get(pk=product.pk)
        # check if product attributes are set correctly
        self.assertEqual(saved_product.name, self.test_product_name)
        self.assertEqual(saved_product.description, self.test_product_description)
        self.assertEqual(saved_product.price, self.test_product_price)
        self.assertEqual(saved_product.category, self.test_category)
        # Ensure created_at, updated_at are set
        self.assertIsNotNone(saved_product.created_at)
        self.assertIsNotNone(saved_product.updated_at)

    @log_execution
    def test_product_category_relationship(self):
        # Test the relationship between product and category
        product = Product.objects.create(
            name=self.test_product_name, price=self.test_product_price, category=self.test_category
        )
        product.full_clean()
        # category is nullable; the assert tells the type checker it is set here
        assert product.category is not None
        self.assertEqual(product.category.name, self.test_category.name)
        self.assertTrue(Category.objects.filter(name=product.category.name).exists())

    @log_execution
    def test_failure_product_creation_without_name(self):
        # Test the failure of product creation without a name
        with self.assertRaises(ValidationError) as ctx:
            product = Product(
                description=self.test_product_description, price=self.test_product_price, category=self.test_category
            )
            product.full_clean()
            product.save()
        self.assertEqual(ctx.exception.message_dict, {"name": ["This field cannot be blank."]})
        self.assertEqual(Product.objects.count(), 0)

    @log_execution
    def test_failure_product_creation_without_price(self):
        # Test the failure of product creation without a price
        with self.assertRaises(ValidationError) as ctx:
            product = Product(
                name=self.test_product_name, description=self.test_product_description, category=self.test_category
            )
            product.full_clean()
            product.save()
        self.assertEqual(ctx.exception.message_dict, {"price": ["This field cannot be null."]})
        self.assertEqual(Product.objects.count(), 0)

    @log_execution
    def test_failure_product_creation_with_invalid_price(self):
        # Test the failure of product creation with an invalid price
        with self.assertRaises(ValidationError) as ctx:
            product = Product(
                name=self.test_product_name,
                description=self.test_product_description,
                price=-10.00,  # Invalid price
                category=self.test_category,
            )
            product.full_clean()
            product.save()
        self.assertEqual(ctx.exception.message_dict, {"price": ["Ensure this value is greater than or equal to 0.00."]})
        self.assertEqual(Product.objects.count(), 0)

    @log_execution
    def test_failure_product_creation_with_too_high_price(self):
        # Test the failure of product creation
        # with a price exceeding max_digits
        with self.assertRaises(ValidationError) as ctx:
            product = Product(
                name=self.test_product_name,
                description=self.test_product_description,
                price=Decimal("1000000.00"),  # Exceeds max_digits
                category=self.test_category,
            )
            product.full_clean()
            product.save()
        self.assertEqual(
            ctx.exception.message_dict, {"price": ["Ensure that there are no more than 6 digits in total."]}
        )
        self.assertEqual(Product.objects.count(), 0)

    @log_execution
    def test_product_string_representation(self):
        # Test the string representation of a product
        product = Product.objects.create(
            name=self.test_product_name, price=self.test_product_price, category=self.test_category
        )
        self.assertEqual(str(product), self.test_product_name)
        self.assertEqual(str(product), self.test_product_name)

    # TAG TESTS
    def _create_product(self, name: str = "Test Product") -> Product:
        """Create and save a product in the test category.

        Args:
            name (str): The name of the product.

        Returns:
            Product: The saved product, without tags.
        """
        product: Product = Product.objects.create(name=name, price=self.test_product_price, category=self.test_category)
        return product

    @log_execution
    def test_product_without_tags_is_valid(self) -> None:
        """Check that tags are optional: a product without tags passes validation and has no tags."""
        product: Product = self._create_product()
        product.full_clean()
        self.assertEqual(product.tags.count(), 0)

    @log_execution
    def test_product_with_multiple_tags(self) -> None:
        """Check that a product can have several tags, returned in alphabetical order."""
        product: Product = self._create_product()
        tag_second: Tag = Tag.objects.create(name="Second")
        tag_first: Tag = Tag.objects.create(name="First")
        product.tags.add(tag_second, tag_first)
        self.assertEqual(product.tags.count(), 2)
        # Tag.Meta.ordering = ["name"]
        self.assertQuerySetEqual(product.tags.all(), [tag_first, tag_second])

    @log_execution
    def test_tag_shared_between_products(self) -> None:
        """Check that one tag can belong to several products and is reachable via `tag.products`."""
        first_product: Product = self._create_product("First Product")
        second_product: Product = self._create_product("Second Product")
        tag: Tag = Tag.objects.create(name="First")
        first_product.tags.add(tag)
        second_product.tags.add(tag)
        self.assertEqual(Tag.objects.count(), 1)
        self.assertQuerySetEqual(tag.products.order_by("name"), [first_product, second_product])

    @log_execution
    def test_adding_same_tag_twice_is_stored_once(self) -> None:
        """Check that adding a tag a product already has doesn't create a duplicate link."""
        product: Product = self._create_product()
        tag: Tag = Tag.objects.create(name="First")
        product.tags.add(tag)
        product.tags.add(tag)
        self.assertEqual(product.tags.count(), 1)

    @log_execution
    def test_removing_tag_from_product(self) -> None:
        """Check that removing a tag from a product unlinks it but keeps the tag itself."""
        product: Product = self._create_product()
        tag_second: Tag = Tag.objects.create(name="Second")
        tag_first: Tag = Tag.objects.create(name="First")
        product.tags.add(tag_second, tag_first)
        product.tags.remove(tag_second)
        self.assertQuerySetEqual(product.tags.all(), [tag_first])
        self.assertTrue(Tag.objects.filter(name="Second").exists())

    @log_execution
    def test_deleting_tag_keeps_product(self) -> None:
        """Check that deleting a tag removes it from its products, but keeps the products."""
        product: Product = self._create_product()
        tag: Tag = Tag.objects.create(name="First")
        product.tags.add(tag)
        tag.delete()
        self.assertEqual(Product.objects.count(), 1)
        self.assertEqual(product.tags.count(), 0)

    @log_execution
    def test_deleting_product_keeps_tags(self) -> None:
        """Check that deleting a product keeps its tags, which then belong to no product."""
        product: Product = self._create_product()
        tag: Tag = Tag.objects.create(name="First")
        product.tags.add(tag)
        product.delete()
        self.assertEqual(Tag.objects.count(), 1)
        self.assertEqual(tag.products.count(), 0)
        
