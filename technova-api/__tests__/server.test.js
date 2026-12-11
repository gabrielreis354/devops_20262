const request = require('supertest');
const app = require('../server');
const axios = require('axios');

jest.mock('axios');

describe('Health Check', () => {
  it('GET /health deve retornar status 200', async () => {
    const res = await request(app).get('/health');
    expect(res.statusCode).toBe(200);
  });

  it('GET /health deve retornar status ok', async () => {
    const res = await request(app).get('/health');
    expect(res.body.status).toBe('ok');
  });

  it('GET /health deve retornar timestamp', async () => {
    const res = await request(app).get('/health');
    expect(res.body.timestamp).toBeDefined();
  });
});

describe('Orders API', () => {
  it('GET /api/orders deve retornar array', async () => {
    const res = await request(app).get('/api/orders');
    expect(res.statusCode).toBe(200);
    expect(Array.isArray(res.body)).toBe(true);
  });

  it('GET /api/orders deve retornar orders com campos corretos', async () => {
    const res = await request(app).get('/api/orders');
    expect(res.body.length).toBeGreaterThan(0);
    expect(res.body[0]).toHaveProperty('id');
    expect(res.body[0]).toHaveProperty('product');
    expect(res.body[0]).toHaveProperty('quantity');
    expect(res.body[0]).toHaveProperty('status');
  });

  it('GET /api/orders/:id deve retornar order específica', async () => {
    const res = await request(app).get('/api/orders/1');
    expect(res.statusCode).toBe(200);
    expect(res.body.id).toBe(1);
  });

  it('GET /api/orders/:id deve retornar 404 para id inexistente', async () => {
    const res = await request(app).get('/api/orders/999');
    expect(res.statusCode).toBe(404);
    expect(res.body.error).toBe('Order not found');
  });

  it('POST /api/orders deve criar nova order', async () => {
    const newOrder = { product: 'Mouse Gamer', quantity: 3 };
    const res = await request(app).post('/api/orders').send(newOrder);
    expect(res.statusCode).toBe(201);
    expect(res.body.product).toBe('Mouse Gamer');
    expect(res.body.status).toBe('pending');
  });

  it('POST /api/orders deve retornar 400 sem campos obrigatórios', async () => {
    const res = await request(app).post('/api/orders').send({});
    expect(res.statusCode).toBe(400);
    expect(res.body.error).toBeDefined();
  });
});

describe('Integração com technova-notifications', () => {
  it('POST /api/orders dispara a notificação e marca notificationSent = true', async () => {
    axios.post.mockResolvedValueOnce({ status: 201 });
    const res = await request(app)
      .post('/api/orders')
      .send({ product: 'Monitor 4K', quantity: 2, customerEmail: 'e2e@technova.com' });
    expect(res.statusCode).toBe(201);
    expect(res.body.notificationSent).toBe(true);
    expect(axios.post).toHaveBeenCalledWith(
      expect.stringContaining('/notifications/send'),
      expect.objectContaining({ orderId: String(res.body.id), customerEmail: 'e2e@technova.com', type: 'order_created' }),
      expect.any(Object)
    );
  });

  it('POST /api/orders continua criando o pedido se notifications estiver fora do ar', async () => {
    axios.post.mockRejectedValueOnce(new Error('connect ECONNREFUSED'));
    const res = await request(app).post('/api/orders').send({ product: 'Teclado', quantity: 1 });
    expect(res.statusCode).toBe(201);
    expect(res.body.notificationSent).toBe(false);
  });
});
