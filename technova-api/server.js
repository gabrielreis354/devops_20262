const express = require('express');
const cors = require('cors');
const axios = require('axios');

const app = express();

const NOTIFICATIONS_URL = process.env.NOTIFICATIONS_URL || 'http://localhost:3001';

app.use(cors());
app.use(express.json());

// Health check
app.get('/health', (req, res) => {
  res.status(200).json({
    status: 'ok',
    timestamp: new Date().toISOString(),
    version: process.env.npm_package_version || '1.0.0'
  });
});

// Orders routes
const orders = [
  { id: 1, product: 'Notebook TechNova Pro', quantity: 2, status: 'pending' },
  { id: 2, product: 'Monitor UltraWide 34"', quantity: 1, status: 'shipped' },
  { id: 3, product: 'Teclado Mecânico RGB', quantity: 5, status: 'delivered' }
];

app.get('/api/orders', (req, res) => {
  res.json(orders);
});

app.get('/api/orders/:id', (req, res) => {
  const order = orders.find(o => o.id === parseInt(req.params.id));
  if (!order) {
    return res.status(404).json({ error: 'Order not found' });
  }
  res.json(order);
});

app.post('/api/orders', async (req, res) => {
  const { product, quantity, customerEmail } = req.body;
  if (!product || !quantity) {
    return res.status(400).json({ error: 'Product and quantity are required' });
  }
  const newOrder = {
    id: orders.length + 1,
    product,
    quantity,
    status: 'pending'
  };
  orders.push(newOrder);

  // Dispara a notificação no technova-notifications. Resiliência: se o serviço
  // estiver fora do ar, o pedido continua criado (notificationSent = false).
  try {
    await axios.post(`${NOTIFICATIONS_URL}/notifications/send`, {
      orderId: String(newOrder.id),
      customerEmail: customerEmail || 'cliente@technova.com',
      type: 'order_created',
      message: `Pedido ${newOrder.id} criado: ${quantity}x ${product}`
    }, { timeout: 2000 });
    newOrder.notificationSent = true;
  } catch (error) {
    newOrder.notificationSent = false;
    console.error(`[ORDER] Falha ao enviar notificação: ${error.message}`);
  }

  res.status(201).json(newOrder);
});

// Só inicia o servidor se não estiver em modo de teste
if (process.env.NODE_ENV !== 'test') {
  const PORT = process.env.PORT || 3000;
  app.listen(PORT, () => {
    console.log(`TechNova API rodando na porta ${PORT}`);
  });
}

module.exports = app;
