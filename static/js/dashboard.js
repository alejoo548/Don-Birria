// Menu interactivity
document.querySelectorAll('.menu-item').forEach(item => {
    item.addEventListener('click', (e) => {
        document.querySelectorAll('.menu-item').forEach(i => i.classList.remove('active'));
        item.classList.add('active');
    });
});

// Chart variables
let salesChart = null;
let dishesChart = null;

// Function to load dashboard statistics
async function loadDashboardStats() {
    try {
        const response = await fetch('/api/dashboard-stats');
        const data = await response.json();

        if (data.success) {
            // Update metrics
            const stats = data.stats;
            
            // Total sales
            document.getElementById('total-sales').textContent = `$${stats.total_sales.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
            updateChangeIndicator('sales-change', stats.sales_change);

            // Total orders
            document.getElementById('total-orders').textContent = stats.total_orders.toLocaleString();
            updateChangeIndicator('orders-change', stats.orders_change);

            // Total customers
            document.getElementById('total-customers').textContent = stats.total_customers.toLocaleString();
            updateChangeIndicator('customers-change', stats.customers_change);

            // Average income
            document.getElementById('avg-income').textContent = `$${stats.avg_income.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
            updateChangeIndicator('income-change', stats.income_change);

            // Create monthly sales chart
            createSalesChart(data.monthly_sales);

            // Create top dishes chart
            createDishesChart(data.top_dishes);
        }
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

// Function to update change indicators
function updateChangeIndicator(elementId, changeValue) {
    const element = document.getElementById(elementId);
    const isPositive = changeValue >= 0;
    
    element.className = `metric-change ${isPositive ? 'positive' : 'negative'}`;
    element.textContent = `${isPositive ? '+' : ''}${changeValue}% since last month`;
}

// Function to create monthly sales chart
function createSalesChart(salesData) {
    const ctx = document.getElementById('salesChart').getContext('2d');
    
    // Destroy previous chart if exists
    if (salesChart) {
        salesChart.destroy();
    }

    // Prepare data
    const labels = salesData.map(v => {
        const [year, month] = v.month.split('-');
        const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
        return `${monthNames[parseInt(month) - 1]} ${year}`;
    });

    const salesValues = salesData.map(v => parseFloat(v.sales));
    const ordersValues = salesData.map(v => parseInt(v.orders));

    // Create chart
    salesChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Sales ($)',
                    data: salesValues,
                    borderColor: '#D43F54',
                    backgroundColor: 'rgba(212, 63, 84, 0.1)',
                    tension: 0.4,
                    fill: true,
                    yAxisID: 'y'
                },
                {
                    label: 'Orders',
                    data: ordersValues,
                    borderColor: '#00BCD4',
                    backgroundColor: 'rgba(0, 188, 212, 0.1)',
                    tension: 0.4,
                    fill: true,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) {
                                label += ': ';
                            }
                            if (context.parsed.y !== null) {
                                if (context.datasetIndex === 0) {
                                    label += '$' + context.parsed.y.toLocaleString('en-US', {minimumFractionDigits: 2});
                                } else {
                                    label += context.parsed.y;
                                }
                            }
                            return label;
                        }
                    }
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toLocaleString();
                        }
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    grid: {
                        drawOnChartArea: false,
                    }
                }
            }
        }
    });
}

// Function to create top dishes chart
function createDishesChart(dishesData) {
    const ctx = document.getElementById('dishesChart').getContext('2d');
    
    // Destroy previous chart if exists
    if (dishesChart) {
        dishesChart.destroy();
    }

    // Prepare data
    const labels = dishesData.map(d => d.nombre_platillo);
    const quantities = dishesData.map(d => parseInt(d.total_sold));
    const revenues = dishesData.map(d => parseFloat(d.total_revenue));

    // Create chart
    dishesChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Quantity Sold',
                    data: quantities,
                    backgroundColor: 'rgba(212, 63, 84, 0.8)',
                    borderColor: '#D43F54',
                    borderWidth: 1,
                    yAxisID: 'y'
                },
                {
                    label: 'Revenue ($)',
                    data: revenues,
                    backgroundColor: 'rgba(0, 188, 212, 0.8)',
                    borderColor: '#00BCD4',
                    borderWidth: 1,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) {
                                label += ': ';
                            }
                            if (context.parsed.y !== null) {
                                if (context.datasetIndex === 1) {
                                    label += '$' + context.parsed.y.toLocaleString('en-US', {minimumFractionDigits: 2});
                                } else {
                                    label += context.parsed.y;
                                }
                            }
                            return label;
                        }
                    }
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    beginAtZero: true
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    beginAtZero: true,
                    grid: {
                        drawOnChartArea: false,
                    },
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toLocaleString();
                        }
                    }
                }
            }
        }
    });
}

// Function to load recent orders
async function loadRecentOrders() {
    try {
        const response = await fetch('/api/recent-orders');
        const data = await response.json();

        if (data.success && data.orders.length > 0) {
            const tbody = document.getElementById('orders-tbody');
            tbody.innerHTML = '';

            data.orders.forEach(order => {
                const row = document.createElement('tr');
                row.style.borderBottom = '1px solid #eee';
                
                const statusClass = order.estado === 'exitoso' ? 'success' : 
                                   order.estado === 'pendiente' ? 'warning' : 'danger';
                const statusText = order.estado === 'exitoso' ? 'Success' : 
                                  order.estado === 'pendiente' ? 'Pending' : 'Cancelled';
                
                row.innerHTML = `
                    <td style="padding: 12px;">#${order.id_orden}</td>
                    <td style="padding: 12px;">${order.nombre_usuario}</td>
                    <td style="padding: 12px;">${order.fecha_creacion}</td>
                    <td style="padding: 12px; text-align: right; font-weight: 600;">$${order.total.toFixed(2)}</td>
                    <td style="padding: 12px; text-align: center;">
                        <span style="padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; 
                                     background: ${statusClass === 'success' ? '#d4edda' : statusClass === 'warning' ? '#fff3cd' : '#f8d7da'};
                                     color: ${statusClass === 'success' ? '#155724' : statusClass === 'warning' ? '#856404' : '#721c24'};">
                            ${statusText}
                        </span>
                    </td>
                `;
                tbody.appendChild(row);
            });
        } else {
            document.getElementById('orders-tbody').innerHTML = `
                <tr>
                    <td colspan="5" style="padding: 20px; text-align: center; color: #999;">No recent orders</td>
                </tr>
            `;
        }
    } catch (error) {
        console.error('Error loading recent orders:', error);
        document.getElementById('orders-tbody').innerHTML = `
            <tr>
                <td colspan="5" style="padding: 20px; text-align: center; color: #d43f54;">Error loading orders</td>
            </tr>
        `;
    }
}

// Load all data when page loads
document.addEventListener('DOMContentLoaded', function() {
    loadDashboardStats();
    loadRecentOrders();
    
    // Refresh data every 30 seconds
    setInterval(() => {
        loadDashboardStats();
        loadRecentOrders();
    }, 30000);
});