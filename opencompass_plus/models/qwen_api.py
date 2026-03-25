import os
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional, Union

from opencompass.utils.prompt import PromptList

from opencompass.models.base_api import BaseAPIModel

PromptType = Union[PromptList, str]


class Qwen(BaseAPIModel):
    """Model wrapper around Qwen.

    Documentation:
        https://help.aliyun.com/zh/dashscope/developer-reference/tongyi-thousand-questions/

    Args:
        path (str): The name of qwen model.
            e.g. `qwen-max`
        key (str): Authorization key.
        query_per_second (int): The maximum queries allowed per second
            between two consecutive calls of the API. Defaults to 1.
        max_seq_len (int): Unused here.
        meta_template (Dict, optional): The model's meta prompt
            template if needed, in case the requirement of injecting or
            wrapping of any meta instructions.
        retry (int): Number of retires if the API call fails. Defaults to 2.
    """

    def __init__(self,
                 path: str,
                 key: str,
                 query_per_second: int = 1,
                 max_seq_len: int = 2048,
                 meta_template: Optional[Dict] = None,
                 retry: int = 5,
                 generation_kwargs: Dict = {},
                 disable_data_inspection: bool = True):
        super().__init__(path=path,
                         max_seq_len=max_seq_len,
                         query_per_second=query_per_second,
                         meta_template=meta_template,
                         retry=retry,
                         generation_kwargs=generation_kwargs)
        import dashscope
        # 如果 key 为 'ENV'，则从环境变量读取
        if key == 'ENV':
            api_key = os.environ.get('DASHSCOPE_API_KEY', '')
            if not api_key:
                raise ValueError(
                    'DASHSCOPE_API_KEY environment variable is not set. '
                    'Please set it or provide the key directly.'
                )
        else:
            api_key = key
        dashscope.api_key = api_key
        self.dashscope = dashscope
        
        # 设置是否禁用数据审查
        self.disable_data_inspection = disable_data_inspection

    def generate(
        self,
        inputs: List[PromptType],
        max_out_len: int = 512,
    ) -> List[str]:
        """Generate results given a list of inputs.

        Args:
            inputs (List[PromptType]): A list of strings or PromptDicts.
                The PromptDict should be organized in OpenCompass'
                API format.
            max_out_len (int): The maximum length of the output.

        Returns:
            List[str]: A list of generated strings.
        """
        with ThreadPoolExecutor() as executor:
            results = list(
                executor.map(self._generate, inputs,
                             [max_out_len] * len(inputs)))
        self.flush()
        return results

    def _generate(
        self,
        input: PromptType,
        max_out_len: int = 512,
    ) -> str:
        """Generate results given an input.

        Args:
            inputs (PromptType): A string or PromptDict.
                The PromptDict should be organized in OpenCompass'
                API format.
            max_out_len (int): The maximum length of the output.

        Returns:
            str: The generated string.
        """
        assert isinstance(input, (str, PromptList))
        """{ "messages": [ {"role":"user","content":"请介绍一下你自己"},
        {"role":"assistant","content":"我是通义千问"}, {"role":"user","content":

        "我在上海，周末可以去哪里玩？"}, {"role":"assistant","content": "上海是一个充满活力和文化氛围的城市"},
        {"role":"user","content": "周末这里的天气怎么样？"} ] }
        """

        if isinstance(input, str):
            messages = [{'role': 'user', 'content': input}]
        else:
            messages = []
            msg_buffer, last_role = [], None
            for index, item in enumerate(input):
                if index == 0 and item['role'] == 'SYSTEM':
                    role = 'system'
                elif item['role'] == 'BOT':
                    role = 'assistant'
                else:
                    role = 'user'
                if role != last_role and last_role is not None:
                    messages.append({
                        'content': '\n'.join(msg_buffer),
                        'role': last_role
                    })
                    msg_buffer = []
                msg_buffer.append(item['prompt'])
                last_role = role
            messages.append({
                'content': '\n'.join(msg_buffer),
                'role': last_role
            })
        data = {'messages': messages}
        # 传递 max_tokens 参数（如果 generation_kwargs 中没有设置）
        data.update(self.generation_kwargs)

        max_num_retries = 0
        while max_num_retries < self.retry:
            self.acquire()
            try:
                # 如果需要禁用数据审查，添加 headers 参数
                if self.disable_data_inspection:
                    response = self.dashscope.Generation.call(
                        model=self.path,
                        headers={'X-DashScope-DataInspection': '{"input":"disable","output":"disable"}'},
                        **data,
                    )
                else:
                    response = self.dashscope.Generation.call(
                        model=self.path,
                        **data,
                    )
            except Exception as err:
                print('Request Error:{}'.format(err))
                time.sleep(1)
                continue

            self.release()

            if response is None:
                print('Connection error, reconnect.')
                # if connect error, frequent requests will casuse
                # continuous unstable network, therefore wait here
                # to slow down the request
                self.wait()
                continue

            if response.status_code == 200:
                try:
                    # Thinking 模型使用 choices 结构（OpenAI 兼容格式）
                    if response.output.choices and len(response.output.choices) > 0:
                        msg = response.output.choices[0].message.content
                    # 普通模型使用 text 字段
                    elif response.output.text:
                        msg = response.output.text
                    else:
                        # 两者都为空时返回空字符串
                        self.logger.warning(
                            f'Both output.text and output.choices are empty. '
                            f'Model: {self.path}, Response: {response}'
                        )
                        return ''
                    
                    self.logger.debug(msg)
                    return msg
                except (KeyError, AttributeError) as e:
                    print(response)
                    self.logger.error(f'Error extracting response: {e}, status_code: {response.status_code}')
                    time.sleep(1)
                    continue
            if response.status_code == 429:
                print(response)
                time.sleep(2)
                continue
            if response.status_code == 400:
                print('=' * 128)
                print(response)
                msg = 'Output data may contain inappropriate content.'
                return msg

            if ('Range of input length should be ' in response.message
                    or  # input too long
                    'Input data may contain inappropriate content.'
                    in response.message):  # bad input
                print(response.message)
                return ''
            print(response)
            max_num_retries += 1

        raise RuntimeError(response.message)
