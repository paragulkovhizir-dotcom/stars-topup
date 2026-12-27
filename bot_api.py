@asynccontextmanager
async def lifespan(app: FastAPI):
    await bot.delete_webhook(drop_pending_updates=False)
    task = asyncio.create_task(
        dp.start_polling(
            bot,
            handle_signals=False,
            allowed_updates=["message", "pre_checkout_query"],
        )
    )
    try:
        yield
    finally:
        task.cancel()
        await bot.session.close()
