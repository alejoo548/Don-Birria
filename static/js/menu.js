 // REEMPLAZA TODO EL <script> principal en menu.html con este código

 document.addEventListener('DOMContentLoaded', function () {

    // ---
    // PART 1: DEFINE ALL VARIABLES (MODAL, FILTER & CART)
    // ---
    const modal = document.getElementById('dishModal');
    const closeModal = document.getElementById('closeModal');
    const decreaseBtn = document.getElementById('decreaseQty');
    const increaseBtn = document.getElementById('increaseQty');
    const quantityInput = document.getElementById('quantity');
    const dishListContainer = document.getElementById('dishListContainer');
    const addToCartBtn = document.querySelector('.btn-add-cart');
    const buyNowBtn = document.querySelector('.btn-buy-now'); // NUEVO
    const searchInput = document.getElementById('searchInput');
    const categoryFilter = document.getElementById('categoryFilter');
    const noResultsMessage = document.getElementById('noResultsMessage');
    const dishItems = document.querySelectorAll('.dish-item-wrapper');

    // ---
    // PART 2: MODAL LOGIC
    // ---
    if (dishListContainer) {
        dishListContainer.addEventListener('click', function (e) {
            const card = e.target.closest('.dish-card');
            if (card) {
                e.preventDefault();
                const id = card.dataset.id;
                const name = card.dataset.name;
                const price = card.dataset.price;
                const description = card.dataset.description;
                const category = card.dataset.category;
                const image = card.dataset.image;

                document.getElementById('modalTitle').textContent = name;
                document.getElementById('modalPrice').textContent = '$' + price;
                document.getElementById('modalDescription').textContent = description;
                document.getElementById('modalCategory').textContent = category;
                document.getElementById('modalImage').style.backgroundImage = `url('${image}')`;
                quantityInput.value = 1;

                // Set product ID for both buttons
                if (addToCartBtn) {
                    addToCartBtn.dataset.productId = id;
                }
                if (buyNowBtn) {
                    buyNowBtn.dataset.productId = id;
                }

                modal.classList.add('active');
                document.body.style.overflow = 'hidden';
            }
        });
    }

    // Close modal
    if (closeModal) {
        closeModal.addEventListener('click', function () {
            modal.classList.remove('active');
            document.body.style.overflow = '';
        });
    }
    if (modal) {
        modal.addEventListener('click', function (e) {
            if (e.target === modal) {
                modal.classList.remove('active');
                document.body.style.overflow = '';
            }
        });
    }

    // ---
    // PART 3: QUANTITY LOGIC (WITH LIMIT 20)
    // ---
    if (decreaseBtn) {
        decreaseBtn.addEventListener('click', function () {
            let qty = parseInt(quantityInput.value);
            if (qty > 1) { quantityInput.value = qty - 1; }
        });
    }
    if (increaseBtn) {
        increaseBtn.addEventListener('click', function () {
            let qty = parseInt(quantityInput.value);
            if (qty < 20) {
                quantityInput.value = qty + 1;
            }
        });
    }

    // ---
    // PART 4: ADD TO CART LOGIC (AJAX)
    // ---
    if (addToCartBtn) {
        addToCartBtn.addEventListener('click', function () {
            console.log('Add to Cart click detected!');

            const productId = this.dataset.productId;
            const quantity = parseInt(quantityInput.value);

            if (quantity <= 0 || quantity > 20 || isNaN(quantity)) {
                Swal.fire({
                    icon: 'error',
                    title: 'Invalid Quantity',
                    text: 'You can add between 1 and 20 dishes.',
                    confirmButtonColor: '#D43F54',
                    confirmButtonText: 'Accept'
                });
                return;
            }
            sendToCart(productId, quantity, false); // false = no redirect
        });
    }

    // ---
    // PART 5: BUY NOW LOGIC (NUEVO)
    // ---
    if (buyNowBtn) {
        buyNowBtn.addEventListener('click', function () {
            console.log('Buy Now click detected!');

            const productId = this.dataset.productId;
            const quantity = parseInt(quantityInput.value);

            if (quantity <= 0 || quantity > 20 || isNaN(quantity)) {
                Swal.fire({
                    icon: 'error',
                    title: 'Invalid Quantity',
                    text: 'You can add between 1 and 20 dishes.',
                    confirmButtonColor: '#D43F54',
                    confirmButtonText: 'Accept'
                });
                return;
            }
            sendToCart(productId, quantity, true); // true = redirect to checkout
        });
    }

    // ---
    // ASYNC/AWAIT function to send to backend
    // ---
    async function sendToCart(productId, quantity, redirectToCheckout) {
        try {
            const response = await fetch('/add_to_cart', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    product_id: productId,
                    quantity: quantity
                })
            });

            if (!response.ok) {
                throw new Error('Server response was not OK: ' + response.status);
            }

            const data = await response.json();

            if (data.success) {
                // Close modal
                modal.classList.remove('active');
                document.body.style.overflow = '';

                if (redirectToCheckout) {
                    // "Buy Now" - redirect immediately to checkout
                    window.location.href = '/checkout';
                } else {
                    // "Add to Cart" - show success message
                    Swal.fire({
                        icon: 'success',
                        title: 'Added!',
                        text: data.message,
                        confirmButtonText: 'Accept',
                        confirmButtonColor: '#D43F54'
                    });
                }

            } else {
                Swal.fire({
                    icon: 'error',
                    title: 'Oops...',
                    text: data.message,
                    confirmButtonColor: '#D43F54',
                    confirmButtonText: 'Accept'
                });
            }

        } catch (error) {
            console.error('Fetch Error:', error);
            Swal.fire({
                icon: 'error',
                title: 'Connection Error',
                text: 'Could not connect to the server. Check the console (F12).',
                confirmButtonColor: '#D44A5B',
                confirmButtonText: 'Accept'
            });
        }
    }

    // ---
    // PART 6: FILTER LOGIC (ORIGINAL CODE)
    // ---
    function filterDishes() {
        if (!searchInput || !categoryFilter) return;

        const searchTerm = searchInput.value.toLowerCase();
        const categoryValue = categoryFilter.value;
        let visibleItemsCount = 0;

        dishItems.forEach(function (item) {
            const card = item.querySelector('.dish-card');
            if (!card) return;

            const dishName = card.dataset.name.toLowerCase();
            const dishCategory = card.dataset.category || "";
            const nameMatch = dishName.includes(searchTerm);
            const categoryMatch = (categoryValue === "") || (dishCategory === categoryValue);

            if (nameMatch && categoryMatch) {
                item.style.display = '';
                visibleItemsCount++;
            } else {
                item.style.display = 'none';
            }
        });

        if (noResultsMessage) {
            noResultsMessage.style.display = (visibleItemsCount === 0) ? '' : 'none';
        }
    }

    if (searchInput) {
        searchInput.addEventListener('input', filterDishes);
    }
    if (categoryFilter) {
        categoryFilter.addEventListener('change', filterDishes);
    }

}); // <-- END OF DOMContentLoaded