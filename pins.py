from gpiozero import Device


def setup():
    """Pi 5 için çalışan bir pin factory seçer ve adını döndürür."""
    try:
        from gpiozero.pins.lgpio import LGPIOFactory
        Device.pin_factory = LGPIOFactory(chip=15)
    except Exception:
        from gpiozero.pins.rpigpio import RPiGPIOFactory
        Device.pin_factory = RPiGPIOFactory()
    return type(Device.pin_factory).__name__
