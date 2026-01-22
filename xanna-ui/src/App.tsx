import React, { useState, useEffect, useRef } from 'react';
import { Send, Sparkles, Lock, Crown, MessageCircle, Dumbbell, Flower2, Apple, Heart, LogOut, User, CheckCircle, X } from 'lucide-react';

const XannaPlatform = () => {
  const [currentView, setCurrentView] = useState('login');
  const [user, setUser] = useState(null);
  const [language, setLanguage] = useState('ru');
  const [subscription, setSubscription] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [showPaymentModal, setShowPaymentModal] = useState(false);
  const [selectedPlan, setSelectedPlan] = useState(null);
  
  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    loadUserSession();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const t = {
    ru: {
      appName: 'Xanna',
      tagline: 'Твой персональный AI помощник',
      login: 'Вход',
      register: 'Регистрация',
      phone: 'Номер телефона',
      name: 'Ваше имя',
      age: 'Возраст',
      loginBtn: 'Войти',
      registerBtn: 'Зарегистрироваться',
      alreadyHaveAccount: 'Уже есть аккаунт?',
      noAccount: 'Нет аккаунта?',
      profile: 'Профиль',
      mySubscription: 'Моя подписка',
      logout: 'Выйти',
      categories: 'Категории',
      selectCategory: 'Выберите категорию',
      fitness: 'Фитнес',
      beauty: 'Красота',
      nutrition: 'Питание',
      lifestyle: 'Образ жизни',
      fitnessDesc: 'Тренировки и мотивация',
      beautyDesc: 'Уход за кожей и макияж',
      nutritionDesc: 'Здоровое питание',
      lifestyleDesc: 'Советы по жизни',
      activeUntil: 'Активна до',
      noSubscription: 'Нет подписки',
      subscribe: 'Оформить подписку',
      choosePlan: 'Выберите план',
      day1: '1 день',
      days30: '30 дней',
      days90: '90 дней',
      sum: 'сум',
      payWith: 'Оплатить через',
      subscriptionRequired: 'Нужна подписка',
      typeMessage: 'Напишите сообщение...',
      subscriptionExpired: 'Подписка истекла',
      renewSubscription: 'Продлить',
      popularPlan: 'Популярный',
      bestValue: 'Выгодно',
    },
    uz: {
      appName: 'Xanna',
      tagline: 'Sizning AI yordamchingiz',
      login: 'Kirish',
      register: "Royxatdan otish",
      phone: 'Telefon raqami',
      name: 'Ismingiz',
      age: 'Yoshingiz',
      loginBtn: 'Kirish',
      registerBtn: "Royxatdan otish",
      alreadyHaveAccount: 'Akkount bormi?',
      noAccount: 'Akkount yoqmi?',
      profile: 'Profil',
      mySubscription: 'Obuna',
      logout: 'Chiqish',
      categories: 'Kategoriyalar',
      selectCategory: 'Kategoriya tanlang',
      fitness: 'Fitnes',
      beauty: "Gozellik",
      nutrition: 'Ovqatlanish',
      lifestyle: 'Turmush tarzi',
      fitnessDesc: 'Mashqlar va motivatsiya',
      beautyDesc: 'Teri parvarishi',
      nutritionDesc: 'Soglom ovqatlanish',
      lifestyleDesc: 'Hayot maslahatlari',
      activeUntil: 'Faol muddati',
      noSubscription: 'Obuna yoq',
      subscribe: 'Obuna bolish',
      choosePlan: 'Reja tanlang',
      day1: '1 kun',
      days30: '30 kun',
      days90: '90 kun',
      sum: "som",
      payWith: 'Tolash',
      subscriptionRequired: "Obuna kerak",
      typeMessage: 'Xabar yozing...',
      subscriptionExpired: "Obuna tugadi",
      renewSubscription: 'Yangilash',
      popularPlan: 'Ommabop',
      bestValue: 'Foydali',
    }
  };

  const lang = t[language];

  const categories = [
    { id: 'fitness', name: lang.fitness, icon: Dumbbell, desc: lang.fitnessDesc, color: 'from-pink-500 to-rose-500' },
    { id: 'beauty', name: lang.beauty, icon: Flower2, desc: lang.beautyDesc, color: 'from-purple-500 to-pink-500' },
    { id: 'nutrition', name: lang.nutrition, icon: Apple, desc: lang.nutritionDesc, color: 'from-green-500 to-emerald-500' },
    { id: 'lifestyle', name: lang.lifestyle, icon: Heart, desc: lang.lifestyleDesc, color: 'from-orange-500 to-pink-500' }
  ];

  const plans = [
    { id: '1day', name: lang.day1, price: '5000', duration: 1, badge: null },
    { id: '30days', name: lang.days30, price: '99000', duration: 30, badge: lang.popularPlan },
    { id: '90days', name: lang.days90, price: '249000', duration: 90, badge: lang.bestValue }
  ];

  const loadUserSession = () => {
    try {
      const savedUser = localStorage.getItem('xanna_user');
      if (savedUser) {
        setUser(JSON.parse(savedUser));
        setCurrentView('profile');
        const savedSub = localStorage.getItem('xanna_subscription');
        if (savedSub) {
          const sub = JSON.parse(savedSub);
          if (new Date(sub.expiresAt) > new Date()) setSubscription(sub);
        }
      }
    } catch (e) {}
  };

  const handleLogin = (e) => {
    e.preventDefault();
    const phone = e.target.phone.value;
    const users = JSON.parse(localStorage.getItem('xanna_users') || '{}');
    if (users[phone]) {
      setUser(users[phone]);
      localStorage.setItem('xanna_user', JSON.stringify(users[phone]));
      setCurrentView('profile');
    } else {
      alert(language === 'ru' ? 'Пользователь не найден' : 'Topilmadi');
    }
  };

  const handleRegister = (e) => {
    e.preventDefault();
    const userData = { phone: e.target.phone.value, name: e.target.name.value, age: e.target.age.value };
    const users = JSON.parse(localStorage.getItem('xanna_users') || '{}');
    users[userData.phone] = userData;
    localStorage.setItem('xanna_users', JSON.stringify(users));
    setUser(userData);
    localStorage.setItem('xanna_user', JSON.stringify(userData));
    setCurrentView('profile');
  };

  const handleLogout = () => {
    setUser(null);
    setSubscription(null);
    localStorage.removeItem('xanna_user');
    setCurrentView('login');
  };

  const handlePaymentConfirm = () => {
    const expires = new Date();
    expires.setDate(expires.getDate() + selectedPlan.duration);
    const sub = { plan: selectedPlan.id, expiresAt: expires.toISOString() };
    setSubscription(sub);
    localStorage.setItem('xanna_subscription', JSON.stringify(sub));
    setShowPaymentModal(false);
    setSelectedPlan(null);
  };

  const handleCategorySelect = (cat) => {
    if (!subscription || new Date(subscription.expiresAt) <= new Date()) {
      alert(lang.subscriptionRequired);
      return;
    }
    setSelectedCategory(cat);
    const key = `xanna_chat_${user.phone}_${cat.id}`;
    const saved = JSON.parse(localStorage.getItem(key) || '[]');
    setMessages(saved.length ? saved : [{ role: 'assistant', content: `Привет! Я Xanna 💕`, timestamp: new Date().toISOString() }]);
    setCurrentView('chat');
  };

  const handleSendMessage = async (e) => {
    e?.preventDefault();
    if (!inputMessage.trim()) return;
    
    const userMsg = { role: 'user', content: inputMessage, timestamp: new Date().toISOString() };
    const newMsgs = [...messages, userMsg];
    setMessages(newMsgs);
    setInputMessage('');
    setIsTyping(true);
    
    try {
      const res = await fetch('https://api.anthropic.com/v1/messages', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: 'claude-sonnet-4-20250514',
          max_tokens: 1000,
          messages: newMsgs.map(m => ({ role: m.role, content: m.content }))
        })
      });
      const data = await res.json();
      const aiMsg = { role: 'assistant', content: data.content[0].text, timestamp: new Date().toISOString() };
      const updated = [...newMsgs, aiMsg];
      setMessages(updated);
      localStorage.setItem(`xanna_chat_${user.phone}_${selectedCategory.id}`, JSON.stringify(updated));
    } catch (err) {
      console.error(err);
    }
    setIsTyping(false);
  };

  return (
    <div className="font-sans">
      {currentView === 'login' && (
        <div className="min-h-screen bg-gradient-to-br from-pink-100 to-purple-100 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl shadow-2xl p-8 w-full max-w-md">
            <div className="text-center mb-8">
              <div className="inline-flex w-20 h-20 bg-gradient-to-br from-pink-500 to-purple-600 rounded-full items-center justify-center mb-4">
                <Sparkles className="w-10 h-10 text-white" />
              </div>
              <h1 className="text-4xl font-bold bg-gradient-to-r from-pink-600 to-purple-600 bg-clip-text text-transparent">{lang.appName}</h1>
              <p className="text-gray-600 mt-2">{lang.tagline}</p>
            </div>
            <div className="space-y-4">
              <input type="tel" id="loginPhone" placeholder="+998 90 123 45 67" className="w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-pink-500" />
              <button onClick={(e) => {
                const phone = document.getElementById('loginPhone').value;
                if (phone) handleLogin({ preventDefault: () => {}, target: { phone: { value: phone } } });
              }} className="w-full bg-gradient-to-r from-pink-500 to-purple-600 text-white py-3 rounded-xl font-semibold">{lang.loginBtn}</button>
            </div>
            <div className="mt-6 text-center">
              <button onClick={() => setCurrentView('register')} className="text-pink-600">{lang.noAccount}</button>
            </div>
            <div className="mt-4 flex gap-2 justify-center">
              <button onClick={() => setLanguage('ru')} className={`px-4 py-2 rounded-lg ${language === 'ru' ? 'bg-pink-100 text-pink-600' : 'text-gray-600'}`}>RU</button>
              <button onClick={() => setLanguage('uz')} className={`px-4 py-2 rounded-lg ${language === 'uz' ? 'bg-pink-100 text-pink-600' : 'text-gray-600'}`}>UZ</button>
            </div>
          </div>
        </div>
      )}

      {currentView === 'register' && (
        <div className="min-h-screen bg-gradient-to-br from-pink-100 to-purple-100 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl shadow-2xl p-8 w-full max-w-md">
            <h2 className="text-3xl font-bold text-center bg-gradient-to-r from-pink-600 to-purple-600 bg-clip-text text-transparent mb-8">{lang.register}</h2>
            <div className="space-y-4">
              <input type="tel" id="regPhone" placeholder="+998 90 123 45 67" className="w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-pink-500" />
              <input type="text" id="regName" placeholder="Anna" className="w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-pink-500" />
              <input type="number" id="regAge" min="13" placeholder="25" className="w-full px-4 py-3 border rounded-xl focus:ring-2 focus:ring-pink-500" />
              <button onClick={() => {
                const phone = document.getElementById('regPhone').value;
                const name = document.getElementById('regName').value;
                const age = document.getElementById('regAge').value;
                if (phone && name && age) handleRegister({ preventDefault: () => {}, target: { phone: { value: phone }, name: { value: name }, age: { value: age } } });
              }} className="w-full bg-gradient-to-r from-pink-500 to-purple-600 text-white py-3 rounded-xl font-semibold">{lang.registerBtn}</button>
            </div>
            <div className="mt-6 text-center">
              <button onClick={() => setCurrentView('login')} className="text-pink-600">{lang.alreadyHaveAccount}</button>
            </div>
          </div>
        </div>
      )}

      {currentView === 'profile' && user && (
        <div className="min-h-screen bg-gradient-to-br from-pink-100 to-purple-100 p-4">
          <div className="max-w-4xl mx-auto">
            <div className="bg-white rounded-3xl shadow-lg p-6 mb-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="w-16 h-16 bg-gradient-to-br from-pink-500 to-purple-600 rounded-full flex items-center justify-center">
                    <User className="w-8 h-8 text-white" />
                  </div>
                  <div>
                    <h2 className="text-2xl font-bold">{user.name}</h2>
                    <p className="text-gray-600">{user.phone}</p>
                  </div>
                </div>
                <button onClick={handleLogout} className="px-4 py-2 hover:bg-gray-100 rounded-xl">
                  <LogOut className="w-5 h-5" />
                </button>
              </div>
            </div>

            <div className="bg-white rounded-3xl shadow-lg p-6 mb-6">
              <div className="flex items-center gap-3 mb-4">
                <Crown className="w-6 h-6 text-yellow-500" />
                <h3 className="text-xl font-bold">{lang.mySubscription}</h3>
              </div>
              {subscription && new Date(subscription.expiresAt) > new Date() ? (
                <div className="bg-green-50 rounded-2xl p-6">
                  <div className="flex items-center gap-2">
                    <CheckCircle className="w-5 h-5 text-green-600" />
                    <span className="text-green-800">{lang.activeUntil}: {new Date(subscription.expiresAt).toLocaleDateString()}</span>
                  </div>
                </div>
              ) : (
                <div className="bg-orange-50 rounded-2xl p-6">
                  <p className="mb-4">{lang.subscriptionRequired}</p>
                  <button onClick={() => setShowPaymentModal(true)} className="w-full bg-gradient-to-r from-pink-500 to-purple-600 text-white py-3 rounded-xl font-semibold">{lang.subscribe}</button>
                </div>
              )}
            </div>

            <div className="bg-white rounded-3xl shadow-lg p-6">
              <h3 className="text-xl font-bold mb-6">{lang.categories}</h3>
              <div className="grid md:grid-cols-2 gap-4">
                {categories.map(cat => {
                  const Icon = cat.icon;
                  return (
                    <button key={cat.id} onClick={() => handleCategorySelect(cat)} className={`bg-gradient-to-br ${cat.color} rounded-2xl p-6 text-left`}>
                      <div className="flex items-center gap-4 mb-3">
                        <div className="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center">
                          <Icon className="w-6 h-6 text-white" />
                        </div>
                        <h4 className="text-xl font-bold text-white">{cat.name}</h4>
                      </div>
                      <p className="text-white/90 text-sm">{cat.desc}</p>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      )}

      {currentView === 'chat' && selectedCategory && (
        <div className="h-screen flex flex-col">
          <div className={`bg-gradient-to-r ${selectedCategory.color} p-4`}>
            <div className="max-w-4xl mx-auto flex items-center gap-3">
              <button onClick={() => { setCurrentView('profile'); setSelectedCategory(null); }} className="p-2 hover:bg-white/20 rounded-xl">
                <X className="w-6 h-6 text-white" />
              </button>
              <h3 className="text-white font-bold">{selectedCategory.name}</h3>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-4 bg-gray-50">
            <div className="max-w-4xl mx-auto space-y-4">
              {messages.map((msg, i) => (
                <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-[80%] rounded-2xl px-4 py-3 ${msg.role === 'user' ? 'bg-gradient-to-r from-pink-500 to-purple-600 text-white' : 'bg-white shadow'}`}>
                    <p>{msg.content}</p>
                  </div>
                </div>
              ))}
              {isTyping && (
                <div className="flex justify-start">
                  <div className="bg-white rounded-2xl px-4 py-3">
                    <div className="flex gap-1">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '150ms'}}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '300ms'}}></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          </div>

          <div className="bg-white border-t p-4">
            <div className="max-w-4xl mx-auto">
              <div className="flex gap-2">
                <input value={inputMessage} onChange={(e) => setInputMessage(e.target.value)} onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()} placeholder={lang.typeMessage} className="flex-1 px-4 py-3 border rounded-xl focus:ring-2 focus:ring-pink-500" />
                <button onClick={handleSendMessage} className="p-3 bg-gradient-to-r from-pink-500 to-purple-600 text-white rounded-xl">
                  <Send className="w-6 h-6" />
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {showPaymentModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-3xl p-6 max-w-md w-full">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-2xl font-bold">{lang.choosePlan}</h3>
              <button onClick={() => { setShowPaymentModal(false); setSelectedPlan(null); }} className="p-2 hover:bg-gray-100 rounded-xl">
                <X className="w-6 h-6" />
              </button>
            </div>
            {!selectedPlan ? (
              <div className="space-y-3">
                {plans.map(plan => (
                  <button key={plan.id} onClick={() => setSelectedPlan(plan)} className="w-full bg-pink-50 hover:bg-pink-100 rounded-2xl p-4 text-left relative">
                    {plan.badge && <span className="absolute top-2 right-2 bg-yellow-400 text-xs px-2 py-1 rounded-full">{plan.badge}</span>}
                    <h4 className="font-bold">{plan.name}</h4>
                    <p className="text-2xl font-bold text-pink-600">{plan.price} {lang.sum}</p>
                  </button>
                ))}
              </div>
            ) : (
              <div>
                <div className="bg-pink-50 rounded-2xl p-4 mb-6">
                  <h4 className="font-bold">{selectedPlan.name}</h4>
                  <p className="text-2xl font-bold text-pink-600">{selectedPlan.price} {lang.sum}</p>
                </div>
                <p className="mb-4">{lang.payWith}:</p>
                <div className="space-y-2">
                  <button onClick={handlePaymentConfirm} className="w-full border-2 border-gray-200 hover:border-pink-500 rounded-xl p-4 flex items-center gap-3">
                    <span className="text-3xl">💳</span>
                    <span className="font-semibold">Click</span>
                  </button>
                  <button onClick={handlePaymentConfirm} className="w-full border-2 border-gray-200 hover:border-pink-500 rounded-xl p-4 flex items-center gap-3">
                    <span className="text-3xl">💰</span>
                    <span className="font-semibold">Payme</span>
                  </button>
                  <button onClick={handlePaymentConfirm} className="w-full border-2 border-gray-200 hover:border-pink-500 rounded-xl p-4 flex items-center gap-3">
                    <span className="text-3xl">🏦</span>
                    <span className="font-semibold">Paynet</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default XannaPlatform;