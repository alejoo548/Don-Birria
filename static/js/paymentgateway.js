document.addEventListener('DOMContentLoaded', function() {
    
    // ============================================
    // FORMATEO DE TARJETA (mantener lo que ya tienes)
    // ============================================
    
    // Formatear número de tarjeta con espacios cada 4 dígitos
    const cardNumberInput = document.getElementById('cardNumber');
    if (cardNumberInput) {
        cardNumberInput.addEventListener('input', function(e) {
            // Remover todos los espacios
            let value = e.target.value.replace(/\s/g, '');
            // Solo permitir números
            value = value.replace(/[^0-9]/g, '');
            // Agrupar en bloques de 4
            let formattedValue = value.match(/.{1,4}/g);
            e.target.value = formattedValue ? formattedValue.join(' ') : value;
        });
    }

    // Formatear fecha de expiración (MM / YY)
    const cardExpiryInput = document.getElementById('cardExpiry');
    if (cardExpiryInput) {
        cardExpiryInput.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\s/g, '').replace(/\//g, '');
            // Solo permitir números
            value = value.replace(/[^0-9]/g, '');
            if (value.length >= 2) {
                e.target.value = value.slice(0, 2) + ' / ' + value.slice(2, 4);
            } else {
                e.target.value = value;
            }
        });
    }

    // Solo permitir números en CVC
    const cardCVCInput = document.getElementById('cardCVC');
    if (cardCVCInput) {
        cardCVCInput.addEventListener('input', function(e) {
            e.target.value = e.target.value.replace(/[^0-9]/g, '');
        });
    }

    
    // ============================================
    // PAGO CON TARJETA (placeholder por ahora)
    // ============================================
    const cardForm = document.getElementById('cardPaymentForm');
    if (cardForm) {
        cardForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            // Obtener valores del formulario
            const cardName = document.getElementById('cardName').value.trim();
            const cardNumber = document.getElementById('cardNumber').value.replace(/\s/g, '');
            const cardExpiry = document.getElementById('cardExpiry').value.replace(/\s/g, '').replace(/\//g, '');
            const cardCVC = document.getElementById('cardCVC').value;

            // Validaciones básicas
            if (!cardName || !cardNumber || !cardExpiry || !cardCVC) {
                Swal.fire({
                    icon: 'warning',
                    title: 'Missing Information',
                    text: 'Please fill in all card details.',
                    confirmButtonColor: '#D43F54'
                });
                return;
            }

            if (cardNumber.length < 13 || cardNumber.length > 19) {
                Swal.fire({
                    icon: 'error',
                    title: 'Invalid Card',
                    text: 'Please enter a valid card number.',
                    confirmButtonColor: '#D43F54'
                });
                return;
            }

            if (cardExpiry.length !== 4) {
                Swal.fire({
                    icon: 'error',
                    title: 'Invalid Expiry',
                    text: 'Please enter a valid expiry date (MM/YY).',
                    confirmButtonColor: '#D43F54'
                });
                return;
            }

            if (cardCVC.length < 3 || cardCVC.length > 4) {
                Swal.fire({
                    icon: 'error',
                    title: 'Invalid CVC',
                    text: 'Please enter a valid CVC code.',
                    confirmButtonColor: '#D43F54'
                });
                return;
            }

            // Por ahora es un placeholder
            Swal.fire({
                icon: 'info',
                title: 'Coming Soon',
                text: 'Credit card payment integration is in development. Please use PayPal for now.',
                confirmButtonColor: '#D43F54',
                confirmButtonText: 'OK'
            });
        });
    }

    
    // ============================================
    // PAGO CON PAYPAL (IMPLEMENTACIÓN REAL)
    // ============================================
    const paypalBtn = document.getElementById('paypalPaymentBtn');
    
    if (paypalBtn) {
        paypalBtn.addEventListener('click', async function(e) {
            e.preventDefault();
            
            // 1. Deshabilitar el botón para evitar múltiples clicks
            paypalBtn.disabled = true;
            const originalHTML = paypalBtn.innerHTML;
            paypalBtn.innerHTML = '<i class="fa fa-spinner fa-spin"></i> Processing...';
            
            try {
                // 2. Hacer request a nuestro servidor para crear la orden
                console.log('Creating PayPal order...');
                
                const response = await fetch('/create-paypal-order', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                });
                
                // 3. Verificar que la respuesta sea exitosa
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                
                const data = await response.json();
                console.log('PayPal order response:', data);
                
                // 4. Verificar que tengamos el URL de aprobación
                if (data.success && data.approval_url) {
                    // 5. Redirigir al usuario a PayPal
                    console.log('Redirecting to PayPal:', data.approval_url);
                    window.location.href = data.approval_url;
                } else {
                    throw new Error(data.message || 'Error creating PayPal order');
                }
                
            } catch (error) {
                // 6. Manejo de errores
                console.error('PayPal payment error:', error);
                
                Swal.fire({
                    icon: 'error',
                    title: 'Payment Error',
                    text: 'Could not process PayPal payment. Please try again or contact support.',
                    confirmButtonColor: '#D43F54',
                    confirmButtonText: 'OK'
                });
                
                // 7. Rehabilitar el botón si hay error
                paypalBtn.disabled = false;
                paypalBtn.innerHTML = originalHTML;
            }
        });
    }
    

    const navTabs = document.querySelectorAll('.nav-tabs a');
    navTabs.forEach(tab => {
        tab.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-2px)';
        });
        tab.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
    
    // Animación suave al cambiar de tab
    const tabLinks = document.querySelectorAll('[data-toggle="tab"]');
    tabLinks.forEach(link => {
        link.addEventListener('shown.bs.tab', function(e) {
            const targetPane = document.querySelector(e.target.getAttribute('href'));
            if (targetPane) {
                targetPane.style.opacity = '0';
                setTimeout(() => {
                    targetPane.style.transition = 'opacity 0.3s';
                    targetPane.style.opacity = '1';
                }, 10);
            }
        });
    });

});