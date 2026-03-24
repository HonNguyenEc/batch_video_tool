from abc import ABC, abstractmethod


class LoggerGateway(ABC):
    @abstractmethod
    def info(self, message: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def error(self, message: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def exception(self, message: str) -> None:
        raise NotImplementedError
