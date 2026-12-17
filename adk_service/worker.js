// Cloudflare Worker webhook for the ADK service Telegram bot.
// Required Worker secrets: TELEGRAM_BOT_TOKEN, ADMIN_CHAT_ID, WEBHOOK_SECRET.
const API = (token, method) => `https://api.telegram.org/bot${token}/${method}`;

async function tg(env, method, body) {
  const response = await fetch(API(env.TELEGRAM_BOT_TOKEN, method), {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body)
  });
  const result = await response.json();
  if (!result.ok) console.error("Telegram API error", result);
  return result;
}

const keyboard = {
  keyboard: [
    [{ text: "Услуги" }, { text: "Контакты" }],
    [{ text: "Оставить заявку" }]
  ],
  resize_keyboard: true
};

const servicesText = "ADK service — ремонт снегоходов и мотоциклов.\n\n• Диагностика двигателей\n• Капитальный ремонт двигателей\n• Ремонт вариаторов\n• Запчасти и обслуживание\n\nМарки: Yamaha, BRP, Polaris, Arctic Cat, Aodes, Тайга, Буран, Stels, Harley-Davidson, Suzuki, Honda.";

const contactText = "📍 Красноярск, Ленинградская, 56\n📞 +7 913 928-01-60\n\nЧтобы записаться, нажмите «Оставить заявку» и напишите, какая у вас техника и что случилось.";

async function handleUpdate(update, env) {
  const msg = update.message;
  if (!msg || !msg.chat) return;
  const chatId = msg.chat.id;
  const text = (msg.text || "").trim();
  const from = msg.from || {};
  const name = [from.first_name, from.last_name].filter(Boolean).join(" ") || "Без имени";
  const username = from.username ? "@" + from.username : "не указан";

  if (text === "/start" || text === "/help") {
    await tg(env, "sendMessage", {
      chat_id: chatId,
      text: "Здравствуйте! Это бот ADK service.\nПоможем с ремонтом снегоходов и мотоциклов. Выберите раздел или отправьте сообщение.",
      reply_markup: keyboard
    });
    return;
  }
  if (text === "Услуги" || text === "/services") {
    await tg(env, "sendMessage", { chat_id: chatId, text: servicesText, reply_markup: keyboard });
    return;
  }
  if (text === "Контакты" || text === "/contacts") {
    await tg(env, "sendMessage", { chat_id: chatId, text: contactText, reply_markup: keyboard });
    return;
  }
  if (text === "Оставить заявку") {
    await tg(env, "sendMessage", {
      chat_id: chatId,
      text: "Напишите одним сообщением: марку и модель техники, год выпуска, что неисправно и ваш номер телефона. Мы передадим заявку мастеру.",
      reply_markup: keyboard
    });
    return;
  }

  const details = msg.contact
    ? "Контакт: " + (msg.contact.phone_number || "номер не указан")
    : (text || "[сообщение без текста]");
  await tg(env, "sendMessage", {
    chat_id: env.ADMIN_CHAT_ID,
    text: "🔔 Новая заявка ADK service\n\nИмя: " + name +
      "\nTelegram: " + username +
      "\nID клиента: " + chatId +
      "\n\nСообщение:\n" + details
  });
  await tg(env, "sendMessage", {
    chat_id: chatId,
    text: "Спасибо! Заявка передана в ADK service. Для срочной связи: +7 913 928-01-60.",
    reply_markup: keyboard
  });
}

export default {
  async fetch(request, env) {
    if (request.method !== "POST") return new Response("ADK service bot is running");
    const secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token");
    if (!env.WEBHOOK_SECRET || secret !== env.WEBHOOK_SECRET) {
      return new Response("Forbidden", { status: 403 });
    }
    let update;
    try { update = await request.json(); }
    catch { return new Response("Bad Request", { status: 400 }); }
    await handleUpdate(update, env);
    return new Response("ok");
  }
};
