const notificationService = require('../src/services/notificationService');

describe('notificationService', () => {
  beforeEach(() => notificationService.clear());

  it('create registra a notificação com status sent e id', () => {
    const n = notificationService.create({ orderId: 1, customerEmail: 'a@b.com', type: 't', message: 'm' });
    expect(n.id).toMatch(/^notif-/);
    expect(n.status).toBe('sent');
    expect(n.orderId).toBe('1');
  });

  it('getByOrderId aceita número ou texto', () => {
    notificationService.create({ orderId: 7, customerEmail: 'a@b.com', type: 't', message: 'm' });
    expect(notificationService.getByOrderId(7)).toHaveLength(1);
    expect(notificationService.getByOrderId('7')).toHaveLength(1);
  });

  it('getAll devolve cópia e clear esvazia', () => {
    notificationService.create({ orderId: 1, customerEmail: 'a@b.com', type: 't', message: 'm' });
    const copy = notificationService.getAll();
    copy.pop();
    expect(notificationService.getAll()).toHaveLength(1);
    notificationService.clear();
    expect(notificationService.getAll()).toHaveLength(0);
  });
});
