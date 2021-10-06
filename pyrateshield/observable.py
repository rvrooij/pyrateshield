

class Observable:
    """
    Superclass to generate events that can be observed externally.
    Used for a Model, View, Controller (MVC) GUI design
    """
    def __init__(self):
        self.callbacks = {}
        
    def __getstate__(self):
        state = self.__dict__.copy()
        del state['callbacks']
        return state 

    def connect(self, listener, event_name, callback):
        """
        Add a listener for a specific event.

        Parameters
        ----------
        listener : Object
            Object that listens for event.
        event_name : string
            Name of event that is listent to.
        callback : function
            Function that is called when event is emitted/generated.
            A single positional argument is passed that contais specific data
            for the event.

        Returns
        -------
        None.

        """
        if listener not in self.callbacks.keys():
            self.callbacks[listener] = {}
        if event_name not in self.callbacks[listener].keys():
            self.callbacks[listener][event_name] = [True, callback]

    def disconnect(self, listener=None, event_name=None):
        """
        Remove a specific listener/listener

        Parameters
        ----------
        listener : Object
            Object that listens for event.
        event_name : string, optional
            DIf specified only a specific event is removed for this listener.
            If None all events are unsubscribed. The default is None.

        Returns
        -------
        None.

        """
        if listener is None:
            self.callbacks.clear()
        
        if listener in self.callbacks:
            if event_name is None:
                self.callbacks.pop(listener)
            elif event_name in self.callbacks[listener]:
                self.callbacks[listener].pop(event_name)
                if len(self.callbacks[listener]) == 0:
                    self.callbacks.pop(listener)

    def disable_connection(self, listener=None, event_name=None):
        """
        Disable a listener for events (temporarily).

        Parameters
        ----------
        listener : Object
            Object that listens for event.
        event_name : string, optional
            DIf specified only a specific event is disabled for this listener.
            If None all events are disabled. The default is None.

        Returns
        -------
        None.

        """
        if listener is None:
            print('Disable!!')
            for listener in self.callbacks.keys():
                self.disable_connection(listener=listener, event_name=event_name)
        else:
            if event_name:
                self.callbacks[listener][event_name][0] = False
            else:
                for event_name in self.callbacks[listener].keys():
                    self.callbacks[listener][event_name][0] = False


    def enable_connection(self, listener=None, event_name=None):
        """
        Enable a listener for events (temporarily).

        Parameters
        ----------
        listener : Object
            Object that listens for event.
        event_name : string, optional
            DIf specified only a specific event is enabled for this listener.
            If None all events are enabled. The default is None.

        Returns
        -------
        None.

        """
        if listener is None:
            print('Enable!!')
            for listener in self.callbacks.keys():
                self.enable_connection(listener=listener, event_name=event_name)
        else:
            if event_name:
                self.callbacks[listener][event_name][0] = True
            else:
                for event_name in self.callbacks[listener].keys():
                    self.callbacks[listener][event_name][0] = True


    def emit(self, event_name, event_data=None):
        """
        Generate/Emit an event

        Parameters
        ----------
        event_name : string
            Name of the event that is generated/emitted.
        event_data : Object, optional
            Event data that is passed to listeners/listeners.
            The default is None.

        Returns
        -------
        None.

        """
        
        # mouse interactions add and remove callbacks quickly create copy
        # to prevent dictionary changes during iteration
        
        for listener, events in self.callbacks.copy().items():
            if event_name in events.keys():
                enabled, callback = self.callbacks[listener][event_name]
                if enabled:
                    callback(event_data)
                else:
                    print('disabled!!')

